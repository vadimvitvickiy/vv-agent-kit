"""Inspect local integrations, manage portable fallback or stage a native upgrade."""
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


def recovery(method, legacy=False):
    instruction = ('Resume the requested task only.' if legacy else
                   'Restore guidance only. Report gaps or confirm readiness and wait for a new request.')
    return ('---\nname: vvkit\ndescription: Restore vvkit engineering guidance after context loss or on explicit request.\n---\n'
            f'Read {json.dumps(str(method))} and the target project rules. {instruction}\n')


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
    if str(HERE) not in sys.path:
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
        if not re.search(r'(?m)^\[marketplaces\."?vvkit-engineering"?\]\s*$', config):
            raise ValueError('missing or unfamiliar marketplace; inspect client registration before retry')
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
        if any(not isinstance(r.get('installPath'), str) for r in rows):
            raise ValueError('unknown Claude install path')
        roots = [Path(r['installPath']) for r in rows]
    if PLUGIN not in hints or len(roots) != 1:
        raise ValueError('missing or ambiguous native registration/cache; inspect client plugin list')
    root, = roots
    if not root.is_absolute() or not (root / 'framework/methodology.md').is_file():
        raise ValueError('native methodology unavailable; inspect client plugin list')
    version = (read(root / 'VERSION') or '').strip()
    if version != root.name:
        raise ValueError('native version mismatch')
    if client == 'codex':
        source = re.search(r'(?m)^\[marketplaces\."?vvkit-engineering"?\]\s*source_type = "local"\s*source = "([^"\n]+)"$', config)
        if source and (read(Path(source[1]) / NAME / 'VERSION') or '').strip() != version:
            raise ValueError('marketplace and cache differ; inspect interrupted update before retry')
    print(f'  Native cache v{version} at {root}; {compare(version)}')
    if 'vvkit' in text.lower():
        print('  Manual vvkit references; not owned by installer')
        for path in re.findall(r'`(/[^`\n]+/framework/methodology\.md)`', text):
            method = Path(path)
            if not method.is_file() or (read(method.parents[1] / 'VERSION') or '').strip() != version:
                raise ValueError('missing or stale manual methodology path; reconcile manually')
    return root


def compare_tree(source, target):
    def files(root):
        if root.is_symlink() or not root.is_dir():
            raise ValueError(f'not a regular installation directory: {root}')
        result = {}
        for path in root.rglob('*'):
            if path.is_symlink() or not (path.is_dir() or path.is_file()):
                raise ValueError(f'unexpected installation entry: {path}')
            if path.is_file():
                result[path.relative_to(root)] = (path.read_bytes(), path.stat().st_mode & 0o111)
        return result
    if files(source) != files(target):
        raise ValueError(f'installed files differ; reconcile manually: {target}')


def native_update(client, home, cache, entry, original, apply, switch):
    if BUNDLE:
        raise ValueError('use a trusted checkout to export a native update')
    current = cache.name
    target = kit_version()
    if current == target:
        print('  Already at this version; no changes')
        return
    if compare(current) == 'newer than this kit':
        raise ValueError('refusing downgrade')
    from package import export
    base = home / 'vvkit-native'
    old, new = base / current, base / target
    if base.is_symlink() or new.is_symlink():
        raise ValueError('refusing symlinked native destination')
    swift = (cache / 'skills/writing-swift-tests/SKILL.md').is_file()
    print(f'  Stage {client} marketplace at {new}; optional Swift skill: {swift}')
    if switch:
        if old.resolve() != old or cache.resolve() != cache:
            raise ValueError('refusing redirected native source or cache')
        compare_tree(old / NAME, cache)
        config = home / 'config.toml'
        before = read(config) or ''
        registration = '[marketplaces.vvkit-engineering]\nsource_type = "local"\nsource = '
        source = registration + json.dumps(str(old), ensure_ascii=False) + '\n'
        if before.count(source) != 1 or before.count(str(old)) != 1:
            raise ValueError('expected one standard local Codex registration; reconcile manually')
        changed = before.replace(source, registration + json.dumps(str(new), ensure_ascii=False) + '\n')
        previous = str(old / NAME / 'framework/methodology.md')
        updated = original
        if 'vvkit' in (original or '').lower():
            if original.count(previous) != 1 or f'`{previous}`' not in original:
                raise ValueError('unrecognized manual fallback; reconcile before switching')
            updated = original.replace(previous, str(new / NAME / 'framework/methodology.md'))
            print(f'  Replace only the fallback path `{previous}`')
        print(f'  Switch enabled local Codex plugin from {old}; recheck hook trust afterward')
    if not apply:
        print('  Preview only; --apply will ' + ('stage and switch' if switch else 'stage files only'))
        return
    base.mkdir(mode=0o700, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=base, prefix='.stage-') as tmp:
        stage = Path(tmp) / 'marketplace'
        export(client, stage, swift_testing_skill=swift)
        if new.exists():
            compare_tree(stage, new)
        else:
            stage.rename(new)
    if not switch:
        print('  Staged only. No plugin or fallback changed. See native upgrade instructions.')
        return

    def cli(*args):
        return subprocess.check_output(['codex', 'plugin', *args], cwd=home, timeout=30, text=True)

    def verify(path, version):
        data = json.loads(cli('list', '--marketplace', NAME, '--json'))
        rows = data.get('installed') if isinstance(data, dict) else None
        if not isinstance(rows, list) or len(rows) != 1 or not isinstance(rows[0], dict):
            raise ValueError('unexpected Codex plugin listing')
        if data.get('available') or any(rows[0].get(k) != v for k, v in {
            'pluginId': PLUGIN, 'enabled': True, 'version': version,
            'marketplaceSource': {'sourceType': 'local', 'source': str(path)},
            'source': {'source': 'local', 'path': str(path / NAME)},
        }.items()):
            raise ValueError('expected one enabled local vvkit plugin at the specified version and path')

    verify(old, current)
    compare_tree(old / NAME, cache)
    compare_tree(new / '.agents', old / '.agents')
    if read(entry) != original:
        raise ValueError('instructions changed before switch')
    print(f'  If interrupted inspect the plugin list and restore the local source {old}.', flush=True)
    replace(config, before, changed)
    cli('add', PLUGIN)
    verify(new, target)
    compare_tree(new / NAME, cache.parent / target)
    if read(config) != changed:
        raise ValueError('Codex altered other settings; compare the recovery copy before continuing')
    replace(entry, original, updated)
    print('  Codex plugin verified. Review hook trust and start a fresh session.')


def manage(client, action, apply, switch=False):
    key, name = CLIENTS[client]
    home = Path(os.environ.get(key) or Path.home() / ('.' + client))
    if not home.is_absolute() or home.is_symlink() or '..' in home.parts:
        raise ValueError(f'expected absolute non-symlink client home: {home}')
    home = home.resolve()
    entry = home / name
    skill = home / 'skills/vvkit/SKILL.md'
    if action != 'uninstall' and client == 'codex' and (home / 'AGENTS.override.md').exists():
        raise ValueError('AGENTS.override.md may shadow the entry; reconcile manually')
    original = read(entry)
    print(f'{client}: {entry}; live activation unverified')
    text = original or ''
    # Removing a checksummed block needs no access to the plugin registry.
    portable_removal = action == 'uninstall' and BEGIN in text and client != 'freehand'
    if portable_removal:
        print('  Native settings not inspected or removed; check remaining integrations separately')
    cache = None if portable_removal else inventory(client, home, text)
    if cache:
        if BEGIN in text or END in text:
            raise ValueError('both managed and native references; reconcile manually')
        if action == 'status':
            return
        if action == 'update':
            return native_update(client, home, cache, entry, original, apply, switch)
        raise ValueError('native configuration; do not overlay a portable installation')
    if switch:
        raise ValueError('no native registration found')
    old, remaining = split(text)
    if old and old[0].get('client') != client:
        raise ValueError(f'entry owned by another or unknown client: {entry}')
    if client == 'freehand':
        if skill.parent.is_symlink() or skill.parent.parent.is_symlink():
            raise ValueError('refusing symlinked skill directory')
        prior = read(skill)
        expected_skill = None
        if old:
            expected_skill = recovery(Path(old[0]['root']) / 'framework/methodology.md',
                                      legacy='recovery' not in old[0])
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
        if action == 'update' and old and compare(old[0]['version']) == 'newer than this kit':
            raise ValueError('refusing downgrade')
        if action == 'update' and not old:
            if not apply:
                print('  No managed installation to update')
                return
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
        if client == 'freehand':
            meta['recovery'] = 'restore-only'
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
    parser.add_argument('--switch-native', action='store_true', help='also switch a verified enabled Codex marketplace and exact fallback path')
    args = parser.parse_args()
    if args.switch_native and (args.action, args.client) != ('update', 'codex'):
        parser.error('--switch-native requires update codex')
    if args.apply and (args.action == 'status' or not args.client):
        parser.error('specify one client and a modifying action with --apply')
    clients = [args.client] if args.client else list(CLIENTS)
    failed = False
    for client in clients:
        try:
            manage(client, args.action, args.apply, args.switch_native)
        except (ValueError, OSError, subprocess.SubprocessError) as exc:
            print(f'{client}: {exc}', file=sys.stderr)
            failed = True
    return int(failed)


if __name__ == '__main__':
    sys.exit(main())
