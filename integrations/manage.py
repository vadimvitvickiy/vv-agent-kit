"""Manage a small user-level fallback. No client invocation, trust changes or project edits."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
BUNDLE = (HERE / 'VERSION').is_file()
CLIENTS = {'freehand': ('FREEHAND_HOME', 'AGENTS.md'), 'codex': ('CODEX_HOME', 'AGENTS.md'),
           'claude': ('CLAUDE_CONFIG_DIR', 'CLAUDE.md')}
BEGIN = '<!-- vvkit:begin '
END = '<!-- vvkit:end -->'


def read(path):
    if path.is_symlink():
        raise ValueError(f'refusing symlink: {path}')
    if not path.exists():
        return None
    if not path.is_file() or path.stat().st_nlink != 1:
        raise ValueError(f'not a private regular file: {path}')
    return path.read_bytes().decode('utf-8')


def replace(path, before, after):
    if before == after:
        return
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    if read(path) != before:
        raise ValueError(f'changed since inspection: {path}')
    if before is not None:
        # Private recovery copy, never a hard link to a mutable original.
        with tempfile.NamedTemporaryFile(dir=path.parent, prefix=f'.{path.name}.vvkit-',
                                         suffix='.bak', delete=False) as copy:
            copy.write(before.encode('utf-8'))
            copy.flush()
            os.fsync(copy.fileno())
        print(f'  Recovery copy: {copy.name}')
    if after is None:
        if read(path) != before:
            raise ValueError(f'changed before removal: {path}')
        path.unlink()
        return
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        temp = Path(tmp.name)
        tmp.write(after.encode('utf-8'))
    try:
        if before is None:
            os.link(temp, path)  # exclusive creation
        else:
            temp.chmod(stat.S_IMODE(path.stat().st_mode))
            if read(path) != before:
                raise ValueError(f'changed before replacement: {path}')
            os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def split(text):
    if BEGIN not in text and END not in text:
        if 'vvkit' in text.lower():
            raise ValueError('existing vvkit references; reconcile manually before installation')
        return None, text
    if text.count(BEGIN) != 1 or text.count(END) != 1:
        raise ValueError('ambiguous vvkit markers')
    before, _, rest = text.partition(BEGIN)
    header, _, rest = rest.partition(' -->\n')
    body, end, after = rest.partition(END + '\n')
    if not end or digest(body) != header:
        raise ValueError('managed section changed; preserve and reconcile manually')
    meta = json.loads(body.partition('\n')[0].removeprefix('<!-- ').removesuffix(' -->'))
    if not isinstance(meta, dict) or not isinstance(meta.get('created'), bool) or not all(isinstance(meta.get(k), str) for k in ('root', 'version')):
        raise ValueError('invalid vvkit metadata')
    return (meta, before, after), before + after


def recovery(method):
    return ('---\nname: vvkit\ndescription: Restore vvkit engineering guidance after context loss or on explicit request.\n---\n'
            f'Read {json.dumps(str(method))} and the target project rules. Resume the requested task only.\n')


def publish_snapshot(root, export):
    # Stage on the same filesystem. An interrupted export must not occupy
    # the version path or change the instructions pointing at an older kit.
    root.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=root.parent, prefix='.install-') as temp:
        staging = Path(temp) / 'bundle'
        export('standalone', staging)
        if root.exists() or root.is_symlink():
            raise ValueError(f'bundle appeared during export: {root}')
        staging.rename(root)


NAME = 'vvkit-engineering'
PLUGIN = NAME + '@' + NAME


def kit_version():
    if BUNDLE:
        return (HERE / 'VERSION').read_text().strip()
    sys.path.append(str(HERE))
    from package import VERSION
    return VERSION


def compare(version):
    def parts(value):
        if not re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+', value):
            raise ValueError('unknown version; reconcile manually')
        return tuple(map(int, value.split('.')))
    current, target = parts(version), parts(kit_version())
    if current < target:
        return f'update available from this kit: v{kit_version()}'
    return 'newer than this kit' if current > target else 'matches this kit'


def inventory(client, home, text):
    """Offline hints, not a TOML interpreter or authority to mutate plugins."""
    if client == 'freehand':
        return False
    cache = home / 'plugins/cache' / NAME / NAME
    config = read(home / ('config.toml' if client == 'codex' else 'settings.json')) or ''
    registry = read(home / 'plugins/installed_plugins.json') if client == 'claude' else None
    hints = config + '\n' + (registry or '')
    if 'vv-agent-kit' in hints or 'vvkit@' in hints or 'vvkit-swift@' in hints:
        raise ValueError('legacy vvkit configuration; reconcile manually')
    if NAME not in hints and not cache.exists():
        return False
    print('  Native references found; effective enablement and hook trust unverified')
    if client == 'codex':
        section = re.search(r'(?m)^\[plugins\."' + re.escape(PLUGIN) + r'"\]\s*enabled\s*=\s*(true|false)\s*$', config)
        if section:
            print('  Configured enabled = ' + section[1])
        roots = list(cache.iterdir()) if cache.is_dir() else []
    else:
        settings = json.loads(config or '{}')
        registry = json.loads(registry or '{}')
        if not isinstance(settings, dict) or not isinstance(registry, dict):
            raise ValueError('unexpected Claude settings or registry')
        flags, plugins = settings.get('enabledPlugins', {}), registry.get('plugins', {})
        if not isinstance(flags, dict) or not isinstance(plugins, dict):
            raise ValueError('unexpected Claude plugin configuration')
        if isinstance(flags.get(PLUGIN), bool):
            print(f'  User setting enabled = {flags[PLUGIN]}')
        rows = plugins.get(PLUGIN, [])
        if not isinstance(rows, list) or not all(isinstance(r, dict) for r in rows):
            raise ValueError('unexpected Claude plugin scopes')
        roots = [Path(r['installPath']) for r in rows if isinstance(r.get('installPath'), str)]
    if PLUGIN not in hints or len(roots) != 1:
        raise ValueError('missing or ambiguous native registration/cache; inspect client plugin list')
    root, = roots
    if not root.is_absolute() or not (root / 'framework/methodology.md').is_file():
        raise ValueError('native methodology unavailable; inspect client plugin list')
    version = (read(root / 'VERSION') or '').strip()
    if version != root.name:
        raise ValueError('native version mismatch')
    print(f'  Native cache v{version} at {root}; {compare(version)}')
    if 'vvkit' in text.lower():
        print('  Manual vvkit references; not owned by installer')
        for path in re.findall(r'`(/[^`\n]+/framework/methodology\.md)`', text):
            method = Path(path)
            if not method.is_file() or (read(method.parents[1] / 'VERSION') or '').strip() != version:
                raise ValueError('missing or stale manual methodology path; reconcile manually')
    return True


def manage(client, action, apply):
    key, name = CLIENTS[client]
    home = Path(os.environ.get(key) or Path.home() / ('.' + client))
    if not home.is_absolute() or home.is_symlink() or '..' in home.parts:
        raise ValueError(f'expected absolute non-symlink client home: {home}')
    home = home.resolve()
    entry = home / name
    skill = home / 'skills/vvkit/SKILL.md'
    if client == 'codex' and (home / 'AGENTS.override.md').exists():
        raise ValueError('AGENTS.override.md may shadow the entry; reconcile manually')
    original = read(entry)
    print(f'{client}: {entry}; live activation unverified')
    text = original or ''
    if inventory(client, home, text):
        if BEGIN in text or END in text:
            raise ValueError('both managed and native references; reconcile manually')
        if action == 'status':
            return
        raise ValueError('native configuration; do not overlay a portable installation')
    old, remaining = split(text)
    if old and old[0].get('client') != client:
        raise ValueError(f'entry owned by another or unknown client: {entry}')
    if client == 'freehand':
        if skill.parent.is_symlink() or skill.parent.parent.is_symlink():
            raise ValueError('refusing symlinked skill directory')
        prior = read(skill)
        expected_skill = recovery(Path(old[0]['root']) / 'framework/methodology.md') if old else None
        # Record only the intended skill transition. After a process interruption
        # the entry determines the last committed version. Never overwrite an
        # unrelated change, even if a pending transition exists.
        receipt = home / '.vvkit-skill-pending'
        pending = read(receipt)
        transition = digest(json.dumps([expected_skill, prior]))
        if prior != expected_skill and pending != transition:
            raise ValueError('recovery skill missing, changed or already owned; reconcile manually')
        if pending is not None:
            if len(pending) != 64 or any(c not in '0123456789abcdef' for c in pending):
                raise ValueError('unrecognized pending receipt; reconcile manually')
            print('  Interrupted operation; retry the original action with --apply')
            if action == 'status':
                raise ValueError('pending recovery; configuration may be incomplete')
        print(f'  Recovery: /vvkit ({skill}); automatic compaction recovery unsupported')
    if action == 'status':
        if not old:
            print('  No managed fallback or recognized native registration')
            return
        meta = old[0]
        root = Path(meta['root'])
        if not root.is_absolute() or not (root / 'framework/methodology.md').is_file() or (read(root / 'VERSION') or '').strip() != meta['version']:
            raise ValueError('configured methodology missing or version mismatch')
        print(f"  Managed fallback v{meta['version']} at {root}; {compare(meta['version'])}")
        return
    if action == 'uninstall':
        if not old and not (client == 'freehand' and pending is not None):
            print('  Nothing managed')
            return
        new = original if not old else remaining
        if old and not remaining and old[0]['created']:
            new = None
        new_skill = None
        print('  Remove managed instructions only; retain versioned files')
    else:
        if action == 'update' and not old:
            raise ValueError('not installed; use install')
        if BUNDLE:
            root = HERE
            version = (root / 'VERSION').read_text().strip()
        else:
            # Use only code adjacent to this trusted checkout, never the caller's cwd.
            sys.path.append(str(HERE))
            from package import VERSION, export
            version = VERSION
            root = home / 'vvkit' / version
            if root.parent.is_symlink() or root.is_symlink():
                raise ValueError('refusing symlinked bundle location')
        source = root if BUNDLE else HERE.parent
        method = root / 'framework/methodology.md'
        activation = (source / 'framework/activation.md').read_text().strip()
        if not activation or not (source / 'framework/methodology.md').is_file():
            raise ValueError('missing source guidance')
        meta = dict(client=client, root=str(root), version=version, created=old[0]['created'] if old else original is None)
        body = (f'<!-- {json.dumps(meta)} -->\n{activation}\n'
                f'vvkit v{version} methodology: {json.dumps(str(method))}\n')
        block = f'{BEGIN}{digest(body)} -->\n{body}{END}\n'
        new = old[1] + block + old[2] if old else block + remaining
        new_skill = recovery(method)
        if old and action == 'install' and new != original:
            raise ValueError('already managed; use update')
        print(f'  {action} v{version} from {root}\n{activation}')
        if not BUNDLE and root.exists():
            # Never silently reuse an edited installation, even after uninstall.
            with tempfile.TemporaryDirectory() as temp:
                expected = Path(temp) / 'bundle'
                export('standalone', expected)
                for src in expected.rglob('*'):
                    dest = root / src.relative_to(expected)
                    if dest.is_symlink() or (src.is_file() and src.read_bytes() != dest.read_bytes()):
                        raise ValueError(f'conflicting installed file: {dest}')
        elif not BUNDLE and apply:
            publish_snapshot(root, export)
    if not apply:
        print('  Preview only; pass --apply to write')
        return
    if client == 'freehand':
        if prior != expected_skill and prior != new_skill:
            raise ValueError('retry the interrupted action with its original kit version first')
        marker = digest(json.dumps([expected_skill, new_skill]))
        replace(receipt, pending, marker)
        replace(skill, prior, new_skill)
    replace(entry, original, new)
    if client == 'freehand':
        if read(receipt) != marker:
            raise ValueError('pending receipt changed; inspect it before cleanup')
        receipt.unlink()
    print('  Configuration saved. Start a fresh session.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['install', 'status', 'update', 'uninstall'])
    parser.add_argument('client', nargs='?', choices=CLIENTS)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    if args.apply and (args.action == 'status' or not args.client):
        parser.error('specify one client and a modifying action with --apply')
    clients = [args.client] if args.client else list(CLIENTS)
    failed = False
    for client in clients:
        try:
            manage(client, args.action, args.apply)
        except (ValueError, OSError, subprocess.CalledProcessError) as exc:
            print(f'{client}: {exc}', file=sys.stderr)
            failed = True
    return int(failed)


if __name__ == '__main__':
    sys.exit(main())
