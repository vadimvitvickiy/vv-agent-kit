"""Private notebook locator. Discovery reads consent metadata, never notebook text."""
import hashlib
import os
from pathlib import Path


def notebook(create=False, mode=None, apply=False):
    """Use checkout identity, not a remote, basename or shared Git directory."""
    cwd = Path.cwd().resolve()
    root = next((p for p in (cwd, *cwd.parents) if (p / '.git').exists()), cwd)
    key = hashlib.sha256(os.fsencode(root)).hexdigest()
    home = Path(os.environ.get('VVKIT_HOME') or Path.home() / '.vvkit')
    if not home.is_absolute() or '..' in home.parts or home.is_symlink():
        raise ValueError('use an absolute private VVKIT_HOME outside the project')
    home = home.resolve()
    if mode == 'discover' and not home.exists():
        return None
    folder = home / 'projects' / key
    if root == home or root in home.parents or any((p / '.git').exists() for p in (folder, *folder.parents)):
        raise ValueError('personal storage must be outside project checkouts')
    for path in (home, home / 'projects', folder):
        if path.is_symlink():
            raise ValueError('refusing redirected personal storage')
        if create:
            path.mkdir(mode=0o700, exist_ok=True)
        if path.exists() and (not path.is_dir() or path.stat().st_uid != os.getuid() or path.stat().st_mode & 0o077):
            raise ValueError('expected private user-owned note directories')
    note = folder / 'PROJECT.md'
    if note.is_symlink():
        raise ValueError('refusing redirected note')
    if create and not note.exists():
        with os.fdopen(os.open(note, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), 'w') as stream:
            stream.write('# Personal observations\n\nRecheck against current team authority.\n')
    if note.exists():
        info = note.stat()
        if not note.is_file() or info.st_uid != os.getuid() or info.st_nlink != 1 or info.st_mode & 0o077:
            raise ValueError('expected a private, unlinked regular notebook')
    if not mode:
        return note
    marker = folder / '.discover'
    if marker.is_symlink():
        raise ValueError('refusing redirected discovery consent')
    saved = None
    if marker.exists():
        info = marker.stat()
        if (not marker.is_file() or info.st_uid != os.getuid() or info.st_nlink != 1
                or info.st_mode & 0o077 or info.st_size != 64):
            raise ValueError('inspect unexpected discovery marker')
        saved = marker.read_text(encoding='ascii')
        if any(c not in '0123456789abcdef' for c in saved):
            raise ValueError('invalid discovery marker')
    if mode == 'disable':
        if apply and saved:
            marker.unlink()
        return note
    if mode == 'discover' and (not saved or not note.exists()):
        return None
    if not note.exists():
        raise ValueError('create and review the private notebook first')
    identities = [key]
    for item in (root, root / '.git', note):
        if item.exists():
            info = item.lstat()
            identities.append(f'{info.st_dev}:{info.st_ino}:{info.st_ctime_ns if item == note else 0}')
    token = hashlib.sha256(':'.join(identities).encode()).hexdigest()
    if mode == 'discover':
        return note if saved == token else None
    if saved and saved != token:
        raise ValueError('checkout or notebook changed; disable and review before re-enabling discovery')
    if apply and not saved:
        with os.fdopen(os.open(marker, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), 'w') as stream:
            stream.write(token)
    return note


def discover():
    try:
        return notebook(mode='discover')
    except (OSError, ValueError, RuntimeError):
        return None  # optional, never disrupt ordinary work or expose a rejected path
