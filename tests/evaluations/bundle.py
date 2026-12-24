"""One frozen standalone export for product scenarios and Sol trials."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'integrations'))
import package


def identity(directory):
    digest = hashlib.sha256()
    for path in sorted(directory.rglob('*')):
        if path.is_file():
            digest.update(str(path.relative_to(directory)).encode() + b'\0')
            digest.update(hashlib.sha256(path.read_bytes()).digest())
    return digest.hexdigest()


def validate(kit):
    kit = kit.resolve()
    pending = [kit / 'START.md']
    seen = set()
    while pending:
        path = pending.pop()
        if path in seen:
            continue
        seen.add(path)
        for link in re.findall(r'\]\(([^ )#]+)', path.read_text()):
            if ':' in link:
                continue
            target = (path.parent / unquote(link)).resolve()
            if not target.is_relative_to(kit) or not target.exists():
                raise ValueError(f'{path}: unavailable guidance: {link}')
            if target.suffix == '.md':
                pending.append(target)
    for required in ('framework/methodology.md', 'stacks/README.md', 'stacks/swift/review.md',
                     'stacks/swift/guides/swift-testing/README.md'):
        if kit / required not in seen:
            raise ValueError(f'Unreachable guidance: {required}')


def export(kit):
    package.export('standalone', kit)
    validate(kit)
    return dict(revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
                version=package.VERSION, sha256=identity(kit))


if __name__ == '__main__':
    directory = Path(sys.argv[1])
    (directory / 'bundle.json').write_text(json.dumps(export(directory / 'kit'), indent=2) + '\n')
