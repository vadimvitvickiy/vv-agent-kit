#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
exec python3 - "${1:-.}" <<'PY'
from pathlib import Path
import re, subprocess, sys
from urllib.parse import unquote

root = Path(sys.argv[1]).resolve()
if root == Path.cwd():
    paths = subprocess.check_output(['git', 'ls-files', '-co', '--exclude-standard', '-z']).decode().split('\0')
    sources = {root / p for p in paths if p.endswith('.md') and not p.startswith('tests/fixtures/')}
else:
    sources = set(root.rglob('*.md'))
errors = []
links = {}
for source in sorted(sources):
    links[source] = set()
    if not source.is_file():
        errors.append(f'missing document: {source.relative_to(root)}')
        continue
    for n, line in enumerate(source.read_text().splitlines(), 1):
        for url in re.findall(r'\]\(([^ )]+)\)', line):
            if re.match(r'[a-zA-Z]+:|#|\{\{', url):
                continue
            target = (source.parent / unquote(url.split('#')[0])).resolve()
            if not target.exists() or root not in (target, *target.parents):
                errors.append(f'{source.relative_to(root)}:{n}: broken link: {url}')
            links[source].add(target)
seen = set()
todo = [root / 'START.md']
if todo[0] not in sources:
    errors.append('missing START.md')
while todo:
    path = todo.pop()
    if path not in seen:
        seen.add(path)
        todo.extend(links.get(path, ()))
for path in sorted(sources - seen):
    if path.relative_to(root).parts[0] == 'framework':
        errors.append(f'unreachable: {path.relative_to(root)}')
for error in errors:
    print(error)
print(f'{len(sources)} documents, {len(errors)} violations')
sys.exit(bool(errors))
PY
