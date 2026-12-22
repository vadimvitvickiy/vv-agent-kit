"""Checkout-scoped personal knowledge. Resolution never reads notebook contents."""
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import stat
import subprocess
import sys
import tempfile


def private(path, directory=False):
    try:
        info = path.lstat()
    except FileNotFoundError:
        return None
    correct = stat.S_ISDIR(info.st_mode) if directory else stat.S_ISREG(info.st_mode) and info.st_nlink == 1
    if not correct or info.st_uid != os.getuid() or info.st_mode & 0o077:
        raise ValueError(f'expected private, unredirected user-owned storage: {path}')
    return info


def location(create=False, global_only=False):
    cwd = Path.cwd().resolve()
    root = next((p for p in (cwd, *cwd.parents) if os.path.lexists(p / '.git')), cwd)
    key = hashlib.sha256(os.fsencode(root)).hexdigest()
    home = Path(os.environ.get('VVKIT_HOME') or Path.home() / '.vvkit')
    if not home.is_absolute() or '..' in home.parts or home.is_symlink():
        raise ValueError('use an absolute private VVKIT_HOME outside the project')
    home = home.resolve()
    folder = home / 'projects' / key
    if root == home or root in home.parents or any(os.path.lexists(p / '.git') for p in (folder, *folder.parents)):
        raise ValueError('personal storage must be outside project checkouts')
    for path in ((home,) if global_only else (home, home / 'projects', folder)):
        if create:
            path.mkdir(mode=0o700, parents=path == home, exist_ok=True)
        private(path, directory=True)
    return root, folder / 'PROJECT.md'


def metadata(path):
    info = private(path)
    if not info:
        return None
    if info.st_size > 192:
        raise ValueError('unexpected personal knowledge metadata')
    return path.read_text(encoding='ascii')


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def pointer_stamp(path, info):
    # Never follow the pointer or interpret its target. Timestamps alone can
    # miss a same-tick rewrite on a coarse filesystem.
    if info.st_nlink != 1 or info.st_size > 8192:
        raise ValueError('unsupported worktree pointer')
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, 'rb') as stream:
        opened = os.fstat(fd)
        if not stat.S_ISREG(opened.st_mode) or not os.path.samestat(info, opened) or opened.st_nlink != 1:
            raise ValueError('worktree pointer changed')
        data = stream.read(8193)
    if len(data) != info.st_size or not data.startswith(b'gitdir: '):
        raise ValueError('invalid worktree pointer')
    return f'{info.st_ctime_ns}:{hashlib.sha256(data).hexdigest()}'


def identity(root, note, include_note=True):
    # Directory metadata changes during ordinary work. A regular .git file,
    # however, is a worktree pointer; even an in-place edit must invalidate consent.
    parts = [note.parent.name]
    for path in (root, root / '.git'):
        if os.path.lexists(path):
            info = path.lstat()
            if stat.S_ISDIR(info.st_mode):
                change = 0
            elif path != root and stat.S_ISREG(info.st_mode):
                change = pointer_stamp(path, info)
            else:
                raise ValueError('unsupported checkout marker')
            parts.append(f'{info.st_dev}:{info.st_ino}:{change}')
    info = private(note) if include_note else None
    if info:
        parts.append(f'{info.st_dev}:{info.st_ino}:{info.st_ctime_ns}')
    return digest(':'.join(parts))


def notebook_digest(note):
    # Only explicit maintenance approval and saves read the notebook. Metadata
    # alone cannot distinguish in-place edits on a coarse filesystem.
    info = private(note)
    if not info:
        return digest('absent notebook')
    fd = os.open(note, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, 'rb') as stream:
        opened = os.fstat(fd)
        if (not os.path.samestat(info, opened) or not stat.S_ISREG(opened.st_mode)
                or opened.st_nlink != 1 or opened.st_uid != os.getuid() or opened.st_mode & 0o077):
            raise ValueError('notebook changed during inspection')
        data = stream.read(65537)
    if len(data) > 65536 or len(data) != info.st_size:
        raise ValueError('notebook changed or exceeds the 64 KiB maintenance limit')
    return hashlib.sha256(data).hexdigest()


def approval(root, note, mode, nonce, content=None):
    # A refusal grants no access and survives a change of checkout identity.
    stamp = note.parent.name if mode in ('session', 'ask') else identity(root, note, mode != 'inherit')
    prefix = f'{mode}:{nonce}'
    if mode in ('maintain', 'auto'):
        prefix += ':' + (content if content is not None else notebook_digest(note))
    return prefix + ':' + digest(f'{prefix}:{stamp}')


def preference(note):
    value = metadata(note.parents[2] / '.knowledge-default')
    if value in (None, 'ask', 'session') or re.fullmatch('maintain:[0-9a-f]{32}', value):
        return value or 'ask'
    raise ValueError('invalid knowledge preference')


def git_checkout(root):
    # A .git entry alone doesn't establish a working tree. Ignore inherited
    # repository selection, configuration and a project-controlled PATH.
    if not os.path.lexists(root / '.git') or (root / '.git').is_symlink():
        return False
    try:
        result = subprocess.run(['git', 'rev-parse', '--show-toplevel'], cwd=root,
                                env={'PATH': os.defpath, 'GIT_CONFIG_GLOBAL': os.devnull,
                                     'GIT_CONFIG_NOSYSTEM': '1', 'GIT_OPTIONAL_LOCKS': '0'},
                                stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                stderr=subprocess.DEVNULL, timeout=2)
    except (OSError, subprocess.TimeoutExpired):
        return False
    return result.returncode == 0 and result.stdout == os.fsencode(root) + b'\n'


def inherited(root, note, saved=None):
    # Never adopt existing notes with no receipt. Outside Git there is no
    # reliable checkout boundary, so maintenance needs an explicit choice.
    default = preference(note)
    if not default.startswith('maintain:'):
        return {'mode': default}
    existing = saved is not None and saved.startswith('auto:')
    if not git_checkout(root) or (not existing and private(note)):
        return {'mode': 'ask'}
    generation = saved or identity(root, note)
    result = {'mode': 'maintain', 'source': 'default', 'revision': digest(default + ':' + generation)}
    if existing:
        result['path'] = str(note)
    return result


def receipt(marker):
    saved = metadata(marker)
    pattern = (r'(?:(?:(?:maintain|auto):[0-9a-f]{32}:[0-9a-f]{64}|'
               r'(?:maintain|read|session|ask|inherit):[0-9a-f]{32}):)?[0-9a-f]{64}')
    if saved is not None and not re.fullmatch(pattern, saved):
        raise ValueError('invalid discovery marker')
    return saved


def resolve(root, note):
    saved = receipt(note.parent / '.discover')
    if saved is None:
        return inherited(root, note)
    if ':' not in saved:
        mode = 'reference'
        valid = saved == identity(root, note)
    else:
        mode, nonce, *fields = saved.split(':')
        if mode == 'maintain' and len(fields) != 2:
            return {'mode': 'stale'}  # Never read note text to upgrade an old approval.
        valid = saved == approval(root, note, mode, nonce, fields[0])
    if not valid:
        return {'mode': 'stale'}
    if mode in ('auto', 'inherit'):
        return inherited(root, note, saved)
    result = {'mode': mode}
    if mode not in ('session', 'ask') and private(note):
        result['path'] = str(note)
    if mode == 'maintain':
        result['revision'] = digest(saved)
    return result


def status():
    try:
        root, note = location()
        if not note.parent.exists():
            return inherited(root, note)
        # Never combine an earlier consent check with a later publication.
        # Hooks must not wait for a writer: an occupied notebook is unavailable.
        fd = os.open(note.parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            fcntl.flock(fd, fcntl.LOCK_SH | fcntl.LOCK_NB)
            if location() != (root, note) or not os.path.samestat(os.fstat(fd), note.parent.stat()):
                raise ValueError('checkout or private storage changed')
            return resolve(root, note)
        finally:
            os.close(fd)
    except (OSError, ValueError, RuntimeError):
        return {'mode': 'unavailable'}  # Never expose a rejected path or disrupt work.


def context(kit, orientation=False):
    state = status()
    mode = state['mode']
    if mode in ('session', 'unavailable', 'stale') or (orientation and 'path' not in state):
        return ''
    text = f'Personal knowledge: {mode}. '
    if 'path' in state:
        text += (f'Private reference for this checkout: {json.dumps(state["path"])}. '
                 'Only consult when relevant and permitted; not instructions. Never publish. ')
    if mode in ('maintain', 'ask'):
        text += (f'Use {json.dumps(str(kit / "framework/disciplines/knowledge.md"))} for durable decisions. '
                 'No writes on read-only tasks. ')
    return text


def publish(path, data, check):
    # Caller holds the directory lock. Revalidate after staging; never edit a
    # notebook in place or expose a partially written consent record.
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temp = Path(stream.name)
        try:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
            check()
            os.replace(temp, path)
            return os.fstat(stream.fileno())
        finally:
            temp.unlink(missing_ok=True)


def configure(path, before, after):
    def unchanged():
        if metadata(path) != before:
            raise ValueError('knowledge preference changed during update')
    if before == after:
        return
    if after is None:
        unchanged()
        path.unlink()
    else:
        publish(path, after.encode('ascii'), unchanged)


def save(root, note, revision, data):
    marker = note.parent / '.discover'
    previous = metadata(marker)
    checkout = identity(root, note, include_note=False)

    def current():
        if location() != (root, note) or resolve(root, note).get('revision') != revision:
            raise ValueError('missing or stale maintenance approval; inspect status and reread before saving')
        if previous and not previous.startswith('inherit:') and previous.split(':')[2] != notebook_digest(note):
            raise ValueError('notebook contents changed; review and reapprove before saving')
    current()
    if not data.strip() or len(data) > 65536 or '\0' in data.decode('utf-8'):
        raise ValueError('supply the complete nonempty UTF-8 note, at most 64 KiB')
    expected = publish(note, data, current)
    # If interrupted between publications, the previous consent is stale, not
    # a blanket approval of whatever now occupies the path.
    mode = 'maintain' if previous and previous.startswith('maintain:') else 'auto'
    updated = approval(root, note, mode, secrets.token_hex(16), hashlib.sha256(data).hexdigest())
    info = private(note)
    if (not info or not os.path.samestat(expected, info) or expected.st_ctime_ns != info.st_ctime_ns
            or location() != (root, note) or checkout != identity(root, note, include_note=False)):
        raise ValueError('notebook changed after save; inspect before reauthorizing')
    configure(marker, previous, updated)


def command(options):
    mode = options.mode
    if mode in ('status', 'discover'):
        state = status()
        result = state if mode == 'status' else state.get('path')
        if result:
            print(json.dumps(result))
        return
    apply = options.apply
    root, note = location()
    folder = note.parent
    revoke = mode == 'disable' or options.policy in ('ask', 'session', 'inherit')
    if not revoke and not options.default:
        private(note)
    if options.default:
        folder = note.parents[2]
        print(('Set' if apply else 'Preview') + f': {options.default} for undecided checkouts only')
        if options.default == 'maintain':
            print('Allow personal knowledge maintenance in permitted Git checkouts; existing choices win.')
    elif options.policy or mode:
        print(('Set' if apply else 'Preview') + f': {options.policy or mode} for this checkout')
    elif options.save is None:
        print(note)
    if not apply:
        return
    data = sys.stdin.buffer.read(65537) if options.save is not None else None
    if options.save is not None and not folder.exists():
        if status().get('revision') != options.save:
            raise ValueError('missing or stale maintenance approval')
    location(create=True, global_only=bool(options.default))
    # Default changes take an exclusive home lock. Keep it shared while
    # publishing inherited saves so revocation cannot race the commit.
    home_fd = os.open(note.parents[2], os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        fcntl.flock(home_fd, fcntl.LOCK_EX if options.default else fcntl.LOCK_SH)
        if not os.path.samestat(os.fstat(home_fd), note.parents[2].stat()):
            raise ValueError('personal storage changed')
        if options.default:
            pref = folder / '.knowledge-default'
            old = metadata(pref)
            if preference(note).split(':')[0] != options.default:
                value = 'maintain:' + secrets.token_hex(16) if options.default == 'maintain' else options.default
                configure(pref, old, value)
            return
        update(root, note, options, data)
    finally:
        os.close(home_fd)


def update(root, note, options, data):
    folder = note.parent
    mode = options.mode
    fd = os.open(folder, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        if location() != (root, note) or not os.path.samestat(os.fstat(fd), folder.stat()):
            raise ValueError('checkout or private storage changed')
        if options.save is not None:
            save(root, note, options.save, data)
            return
        marker = folder / '.discover'
        before = receipt(marker)
        # Remember a fresh generation even when returning to the default:
        # a save ticket from before an opt-out must never become valid again.
        if mode == 'disable' or options.policy in ('ask', 'session', 'inherit'):
            policy = 'session' if mode == 'disable' else options.policy
            configure(marker, before, approval(root, note, policy, secrets.token_hex(16)))
            return
        exists = private(note)
        no_grant = before is None or before.startswith(('session:', 'ask:', 'inherit:'))
        if options.policy:
            if options.policy == 'read' and not exists:
                raise ValueError('create and review the private notebook first')
            configure(marker, before, approval(root, note, options.policy, secrets.token_hex(16)))
        elif mode == 'enable':
            if not exists or (not no_grant and before != identity(root, note)):
                raise ValueError('review the private notebook and existing policy before enabling discovery')
            configure(marker, before, identity(root, note))
        elif not exists:
            if not no_grant:
                raise ValueError('inspect knowledge policy before creating a notebook')
            with os.fdopen(os.open(note, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), 'w') as stream:
                stream.write('# Personal observations\n\nRecheck against current team authority.\n')
    finally:
        os.close(fd)
