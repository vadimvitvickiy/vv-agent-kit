"""Project the Markdown method into native skills. No runtime dependency."""
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
METHOD = ROOT / 'framework'
ENTRY = METHOD / 'methodology.md'
MARK = '<!-- Generated from framework/; edit the source, not this file. -->'
LINK = re.compile(r'\[([^]]+)\]\(([^)#]+\.md)\)')


def render(check=False):
    catalog = json.loads((ROOT / 'adapters/skills.json').read_text())
    names = {METHOD / item['source']: name for name, item in catalog.items()}
    references = set((METHOD / 'references').glob('*.md'))
    sources = set(METHOD.rglob('*.md'))
    if len(names) != len(catalog) or sources != set(names) | references | {ENTRY}:
        raise ValueError('Check adapter coverage and unique source paths in adapters/skills.json')
    seen = set()
    outputs = {}

    def visit(path):
        if path not in sources:
            raise ValueError(f'Unresolved framework link: {path}')
        if path not in seen:
            seen.add(path)
            for _, href in LINK.findall(path.read_text()):
                visit((path.parent / href).resolve())

    visit(ENTRY)
    if sources - seen:
        raise ValueError(f'Unreachable from methodology: {sources - seen}')

    scope, = [part for part in ENTRY.read_text().split('\n\n') if part.startswith('**Scope:**')]
    for path, name in names.items():
        if not re.fullmatch('[a-z0-9-]+', name):
            raise ValueError(f'Invalid adapter name: {name}')
        folder = ROOT / 'skills' / name

        def project(source):
            def native(match):
                target = (source.parent / match[2]).resolve()
                if target in references:
                    dest = folder / 'references' / target.name
                    if dest not in outputs:
                        outputs[dest] = ''
                        outputs[dest] = project(target)
                    return f'{match[1]} (`references/{target.name}`)'
                if target == path:
                    return match[1]
                return f'{match[1]} (`vvkit:{names[target]}`)'
            return LINK.sub(native, source.read_text())

        body = project(path)
        if name == 'developing-changes':
            body = project(ENTRY) + '\n' + body.split('\n', 1)[1].lstrip()
        else:
            title, rest = body.split('\n\n', 1)
            body = f'{title}\n\n{scope}\n\n{rest}'
        if name == 'delegating-work':
            body += '\nFor host-specific mechanics see `references/subagent-reference.md`.\n'
        for related in catalog[name].get('optional', []):
            body += f'\nOptional when applicable and available: `{related}`.\n'
        description = catalog[name]['description']
        outputs[folder / 'SKILL.md'] = (
            f'---\nname: {name}\ndescription: {description}\n---\n\n{body}')

    for file in (ROOT / 'skills').rglob('*.md'):
        if file not in outputs and MARK in file.read_text():
            raise ValueError(f'Remove obsolete generated file: {file}')
    for file, body in outputs.items():
        text = f'{body.rstrip()}\n\n{MARK}\n'
        if file.is_file() and file.read_text() == text:
            continue
        if check:
            raise SystemExit(f'Stale adapter: {file.relative_to(ROOT)}; run python3 scripts/build-codex.py')
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text)
