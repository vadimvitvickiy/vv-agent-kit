"""Inspect local integrations, manage portable fallback or stage a native upgrade."""
import argparse
import ctypes
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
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


def personal_path(path):
    if path.resolve() != path or any((p / '.git').exists() for p in (path, *path.parents)):
        raise ValueError(f'expected personal destination outside Git checkouts: {path}')


def publish_file(temp, path):
    # Atomic no-replace rename: an interrupted hard-link/unlink pair could
    # leave both names, permanently failing the single-link ownership check.
    libc = ctypes.CDLL(None, use_errno=True)
    src, dst = os.fsencode(temp), os.fsencode(path)
    if sys.platform == 'darwin' and hasattr(libc, 'renamex_np'):
        result = libc.renamex_np(src, dst, 4)  # RENAME_EXCL
    elif sys.platform.startswith('linux') and hasattr(libc, 'renameat2'):
        result = libc.renameat2(-100, src, -100, dst, 1)  # AT_FDCWD, RENAME_NOREPLACE
    else:
        raise OSError('atomic exclusive rename unavailable; no file published')
    if result:
        error = ctypes.get_errno()
        raise OSError(error, os.strerror(error), str(path))


def backup(path, before):
    if before is None:
        return
    personal_path(path)
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=f'.{path.name}.vvkit-',
                                     suffix='.bak', delete=False) as copy:
        copy.write(before.encode('utf-8'))
        copy.flush()
        os.fsync(copy.fileno())
    print(f'  Recovery copy: {copy.name}', flush=True)


def replace(path, before, after):
    if before == after:
        return
    personal_path(path)
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    if read(path) != before:
        raise ValueError(f'changed since inspection: {path}')
    backup(path, before)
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
            publish_file(temp, path)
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


def knowledge_skill(root):
    return ('---\nname: vvkit-knowledge\n'
            'description: Retrieve personal project history and decisions. Maintain durable knowledge after '
            'authorized changes. Skip routine questions answered by current sources.\n---\n'
            f'Use the trusted kit at {json.dumps(str(root))}. Follow its '
            'framework/disciplines/knowledge.md and the project rules. From the target directory run '
            f'{shlex.quote(str(root / "vvkit"))} notes --status. Never grant yourself consent.\n')


def skill_ids(values):
    return [digest(text) if text is not None else None for text in values]


def check_skills(home, old, action):
    paths = [home / 'skills' / name / 'SKILL.md' for name in ('vvkit', 'vvkit-knowledge')]
    expected = [None, None]
    if old:
        meta = old[0]
        expected[0] = digest(recovery(Path(meta['root']) / 'framework/methodology.md', 'recovery' not in meta))
        expected[1] = meta.get('knowledge_skill')
    # A prior release never owned the second name. This must also hold when
    # retrying its removal, including after the entry itself has been removed.
    if action in ('status', 'uninstall') and expected[1] is None:
        paths, expected = paths[:1], expected[:1]
    for path in paths:
        personal_path(path)
    prior = [read(path) for path in paths]
    receipt = home / '.vvkit-skill-pending'
    pending = read(receipt)
    if pending is None:
        if skill_ids(prior) != expected:
            raise ValueError('skill missing, changed or already owned; reconcile manually')
    elif action == 'status':
        raise ValueError('pending recovery; configuration may be incomplete')
    else:
        print('  Interrupted operation; retry the original action with its original kit version')
    print(f'  Recovery: /vvkit ({paths[0]}); automatic compaction recovery unsupported')
    if len(expected) > 1 and expected[1]:
        print(f'  Knowledge: /vvkit-knowledge ({paths[1]})')
    return paths, expected, prior, receipt, pending


def publish_snapshot(root, export):
    # Stage on the same filesystem. An interrupted export must not occupy
    # the version path or change the instructions pointing at an older kit.
    personal_path(root)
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


def version_parts(value):
    if not re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+', value):
        raise ValueError('unknown version; reconcile manually')
    return tuple(map(int, value.split('.')))


def compare(version):
    current, target = version_parts(version), version_parts(kit_version())
    if current < target:
        return f'update available from this kit: v{kit_version()}'
    return 'newer than this kit' if current > target else 'matches this kit'


def portable_ready(root, version, checkout=False):
    if not root.is_absolute() or root.resolve() != root:
        return False
    launcher = root / 'vvkit'
    if (launcher.is_symlink() or not launcher.is_file() or launcher.stat().st_nlink != 1
            or not os.access(launcher, os.X_OK)):
        return False
    required = [root / 'framework/methodology.md', root / 'framework/activation.md',
                root / 'framework/disciplines/knowledge.md']
    if version_parts(version) >= (1, 11, 0):
        required.append(root / ('integrations/notes.py' if checkout else 'notes.py'))
    return all(path.resolve() == path and (read(path) or '').strip() for path in required)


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
        if any(r.get('scope') != 'user' for r in rows):
            raise ValueError('only personal Claude installations are supported')
        if any(not isinstance(r.get('installPath'), str) for r in rows):
            raise ValueError('unknown Claude install path')
        roots = [Path(r['installPath']) for r in rows]
    if PLUGIN not in hints or len(roots) != 1:
        raise ValueError('missing or ambiguous native registration/cache; inspect client plugin list')
    root, = roots
    if not root.is_absolute() or root.parent != cache or root.resolve() != root:
        raise ValueError('expected a personal plugin cache')
    personal_path(root / 'framework/methodology.md')
    if not (root / 'framework/methodology.md').is_file():
        raise ValueError('native methodology unavailable; inspect client plugin list')
    version = (read(root / 'VERSION') or '').strip()
    if not re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+', version) or version != root.name:
        raise ValueError('native version mismatch')
    if client == 'codex':
        source = re.search(r'(?m)^\[marketplaces\."?vvkit-engineering"?\]\s*source_type = "local"\s*source = "([^"\n]+)"$', config)
        if source:
            marketplace = Path(source[1])
            if not marketplace.is_absolute():
                raise ValueError('expected absolute marketplace source')
            if marketplace != home / 'vvkit-native' / version:
                raise ValueError('marketplace and cache differ or source is outside the managed layout')
            personal_path(marketplace / NAME / 'VERSION')
            if (read(marketplace / NAME / 'VERSION') or '').strip() != version:
                raise ValueError('marketplace and cache differ; inspect interrupted update before retry')
    print(f'  Native cache v{version} at {root}; {compare(version)}')
    if 'vvkit' in text.lower():
        print('  Manual vvkit references; not owned by installer')
        for path in re.findall(r'`(/[^`\n]+/framework/methodology\.md)`', text):
            method = Path(path)
            allowed = (root, home / 'vvkit-native' / version / NAME)
            if (method.parents[1] not in allowed or method.resolve() != method or not method.is_file()
                    or (read(method.parents[1] / 'VERSION') or '').strip() != version):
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


def codex_plugin(home, *args):
    return subprocess.check_output(['codex', 'plugin', *args], cwd=home, timeout=30, text=True)


def verify_plugin(home, path):
    data = json.loads(codex_plugin(home, 'list', '--marketplace', NAME, '--json'))
    rows = data.get('installed') if isinstance(data, dict) else None
    if not isinstance(rows, list) or len(rows) != 1 or not isinstance(rows[0], dict):
        raise ValueError('unexpected Codex plugin listing')
    if data.get('available') or any(rows[0].get(k) != v for k, v in {
        'pluginId': PLUGIN, 'enabled': True, 'version': path.name,
        'marketplaceSource': {'sourceType': 'local', 'source': str(path)},
        'source': {'source': 'local', 'path': str(path / NAME)},
    }.items()):
        raise ValueError('expected one enabled local vvkit plugin at the specified version and path')


def switch_inputs(home, old, new, text, retry):
    # Only recognize the exact local registration emitted by the supported CLI.
    config = read(home / 'config.toml') or ''
    registration = '[marketplaces.vvkit-engineering]\nsource_type = "local"\nsource = '
    if not re.search(r'(?m)^\[plugins\."' + re.escape(PLUGIN) + r'"\]\s*enabled = true$', config):
        raise ValueError('expected an enabled Codex plugin; inspect settings')
    candidates = (old, new) if retry else (old,)
    for path in candidates:
        source = registration + json.dumps(str(path), ensure_ascii=False) + '\n'
        if config.count(source) == 1 and config.count(str(path)) == 1:
            changed = config.replace(source, registration + json.dumps(str(new), ensure_ascii=False) + '\n')
            break
    else:
        raise ValueError('expected one standard local Codex registration; reconcile manually')
    updated = text
    if text and ('vvkit' in text.lower() or 'framework/methodology.md' in text):
        for path in candidates:
            method = str(path / NAME / 'framework/methodology.md')
            if (text.count('framework/methodology.md') == 1 and f'`{method}`' in text
                    and text.count(str(path)) == 1 and str(home / 'plugins/cache' / NAME) not in text):
                updated = text.replace(method, str(new / NAME / 'framework/methodology.md'))
                break
        else:
            raise ValueError('ambiguous manual fallback; reconcile before switching')
    return config, changed, updated


def native_update(client, home, cache, entry, original, apply, switch, pending=None):
    if BUNDLE:
        raise ValueError('use a trusted checkout to export a native update')
    target = kit_version()
    current = cache.name
    if compare(current) == 'newer than this kit':
        raise ValueError('refusing downgrade')
    from package import export
    base = home / 'vvkit-native'
    old, new = base / current, base / target
    personal_path(new)
    if switch:
        personal_path(cache)
        personal_path(cache.parent / target)
    if base.is_symlink() or new.is_symlink():
        raise ValueError('refusing symlinked native destination')
    retry = pending is not None
    swift = ((old / NAME if retry else cache) / 'skills/writing-swift-tests/SKILL.md').is_file()
    if switch:
        if old.resolve() != old or cache.resolve() != cache or (cache.parent / target).is_symlink():
            raise ValueError('refusing redirected native source or cache')
        before, changed, updated = switch_inputs(home, old, new, original, retry)
        if updated != original:
            print('  Replace the single exact fallback path after verification')
        if not retry:
            compare_tree(old / NAME, cache)
    # Preview checks the same immutable files, without creating any client paths.
    if apply and not retry:
        base.mkdir(mode=0o700, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=base if apply else None, prefix='.stage-') as tmp:
        stage = Path(tmp) / 'marketplace'
        export(client, stage, swift_testing_skill=swift)
        if switch:
            compare_tree(stage / '.agents', old / '.agents')
        if current == target:
            compare_tree(stage / NAME, cache)
        if new.exists() or retry:
            compare_tree(stage, new)
        elif apply and current != target:
            stage.rename(new)
    if not switch:
        if current == target:
            print('  Cache matches this kit; client enablement and hook trust unverified')
        else:
            print(f'  {"Staged" if apply else "Preview: stage"} {client} marketplace at {new}; plugin and fallback unchanged')
        return

    # The receipt binds the approved result, not a copy of personal instructions.
    # Normalize only the two exact path transitions on retry. Any unrelated edit
    # changes the digest; never roll an entire config back over later edits.
    receipt = home / '.vvkit-codex-pending'
    marker = current + ':' + digest(json.dumps([target, changed, updated, swift]))
    if retry and (marker != pending or current == target):
        raise ValueError('pending switch inputs changed; inspect configuration and backups')
    if cache.parent.exists():
        for installed in cache.parent.iterdir():
            if installed.name not in (current, target):
                raise ValueError('unexpected cache during switch; reconcile manually')
            compare_tree(base / installed.name / NAME, installed)
    if not apply:
        print('  Preview: verify local Codex plugin' + (' and switch' if current != target else '')
              + '; CLI checks pending, hook trust unverified')
        return
    config = home / 'config.toml'
    backup(config, before)
    backup(entry, original)
    if not retry:
        verify_plugin(home, old)
    if read(config) != before or read(entry) != original or read(receipt) != pending:
        raise ValueError('settings changed during CLI checks; compare recovery copies')
    if current == target:
        print('  Already at this version; plugin verified, hook trust unverified')
        return
    if not retry:
        replace(receipt, None, marker)
    print('  If interrupted repeat update codex --switch-native --apply from this kit.', flush=True)
    replace(config, before, changed)
    if not (cache.parent / target).exists():
        codex_plugin(home, 'add', PLUGIN)
    verify_plugin(home, new)
    compare_tree(new / NAME, cache.parent / target)
    if read(config) != changed or read(entry) != original or read(receipt) != marker:
        raise ValueError('settings changed during switch; compare recovery copies')
    replace(entry, original, updated)
    if read(entry) != updated or read(config) != changed or read(receipt) != marker:
        raise ValueError('settings changed before switch completion')
    receipt.unlink()
    print('  Codex plugin verified. Review hook trust and start a fresh session.')


def manage(client, action, apply, switch=False):
    key, name = CLIENTS[client]
    home = Path(os.environ.get(key) or Path.home() / ('.' + client))
    if not home.is_absolute() or home.is_symlink() or '..' in home.parts:
        raise ValueError(f'expected absolute non-symlink client home: {home}')
    home = home.resolve()
    if action != 'status':
        personal_path(home)
    entry = home / name
    if action != 'uninstall' and client == 'codex' and (home / 'AGENTS.override.md').exists():
        raise ValueError('AGENTS.override.md may shadow the entry; reconcile manually')
    original = read(entry)
    print(f'{client}: {entry}; live activation unverified')
    text = original or ''
    if client == 'codex':
        pending = read(home / '.vvkit-codex-pending')
        if pending is not None:
            if not switch or not re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+:[0-9a-f]{64}', pending):
                raise ValueError('pending Codex switch; inspect and retry update codex --switch-native from the same kit')
            cache = home / 'plugins/cache' / NAME / NAME / pending.split(':')[0]
            return native_update(client, home, cache, entry, original, apply, switch, pending)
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
        paths, expected_ids, prior, receipt, pending = check_skills(home, old, action)
    if action == 'status':
        if not old:
            print('  No managed fallback or recognized native registration')
            return
        meta = old[0]
        root = Path(meta['root'])
        if not portable_ready(root, meta['version']) or (read(root / 'VERSION') or '').strip() != meta['version']:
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
        new_skills = [None, None]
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
        if not portable_ready(source, version, checkout=not BUNDLE) or not activation:
            raise ValueError('missing source guidance')
        meta = dict(client=client, root=str(root), version=version, created=old[0]['created'] if old else original is None)
        if client == 'freehand':
            meta['recovery'] = 'restore-only'
            new_skills = [recovery(method), knowledge_skill(root)]
            meta['knowledge_skill'] = digest(new_skills[1])
            print('  Manage personal /vvkit and /vvkit-knowledge skills')
        body = (f'<!-- {json.dumps(meta)} -->\n{activation}\n'
                f'vvkit v{version} methodology: {json.dumps(str(method))}\n')
        body += (f'For relevant history or durable changes, follow the personal knowledge discipline. '
                 f'Check permissions from the target using {shlex.quote(str(root / "vvkit"))} notes --status. '
                 'Never infer write approval from discovery or grant it yourself.\n')
        block = f'{BEGIN}{digest(body)} -->\n{body}{END}\n'
        new = old[1] + block + old[2] if old else block + remaining
        if old and action == 'install' and new != original:
            raise ValueError('already managed; use update')
        print(f'  {action} v{version} from {root}\n{activation}')
        if not BUNDLE and root.exists():
            # Never silently reuse an edited installation, even after uninstall.
            with tempfile.TemporaryDirectory() as temp:
                expected = Path(temp) / 'bundle'
                export('standalone', expected)
                compare_tree(expected, root)
    if client == 'freehand':
        target = skill_ids(new_skills)
        marker = digest(json.dumps([target, digest(new or '')]))
        if pending is not None and (pending != marker or any(
                actual not in (before, after) for actual, before, after in zip(skill_ids(prior), expected_ids, target))):
            raise ValueError('retry the interrupted action with its original kit version first')
    if not apply:
        print('  Preview only; pass --apply to write')
        return
    if action != 'uninstall' and not BUNDLE and not root.exists():
        publish_snapshot(root, export)
    if client == 'freehand':
        replace(receipt, pending, marker)
        for path, before, after in zip(paths, prior, new_skills):
            replace(path, before, after)
    replace(entry, original, new)
    if client == 'freehand':
        if read(receipt) != marker or [read(p) for p in paths] != new_skills[:len(paths)] or read(entry) != new:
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
    if args.action == 'install':
        print('Personal knowledge: ask before retaining by default; installation grants no consent.')
        print('Choose notes --default ask|session|maintain or, from a permitted checkout, notes --policy maintain|read|session.')
        print('Preview first; add --apply to confirm. Existing preferences are preserved.')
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
