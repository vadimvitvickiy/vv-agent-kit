"""Export one local marketplace or standalone instruction bundle. No installation."""
import argparse
import json
from pathlib import Path
import shlex
import shutil
import sys
import subprocess

ROOT = Path(__file__).resolve().parents[1]
NAME = 'vvkit-engineering'
VERSION = '1.11.1'


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + '\n', encoding='utf-8')


def export(client, dest, *, swift_testing_skill=False):
    if swift_testing_skill and client == 'standalone':
        raise ValueError('Native skills require a Codex or Claude plugin')
    # Never sweep in private trials, local settings or contributor instructions.
    files = subprocess.check_output([
        'git', 'ls-files', '-z', '--', 'framework', 'stacks', 'templates', 'START.md', 'LICENSE', 'vvkit',
    ], cwd=ROOT).decode().split('\0')
    dest.mkdir(parents=True, exist_ok=False)
    plugin = dest if client == 'standalone' else dest / NAME
    for name in filter(None, files):
        source = ROOT / name
        if source.resolve() != source or not source.is_file():
            raise ValueError(f'Expected a regular tracked file: {name}')
        target = plugin / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(source, target)
    shutil.copy(ROOT / 'integrations/context.py', plugin)
    shutil.copy(ROOT / 'integrations/manage.py', plugin)
    shutil.copy(ROOT / 'integrations/notes.py', plugin)
    (plugin / 'VERSION').write_text(VERSION + '\n', encoding='utf-8')
    if client == 'standalone':
        return

    shutil.copy(ROOT / 'integrations/PLUGIN.md', plugin / 'README.md')
    desc = 'Apply the vvkit engineering methodology on every project request.'
    manifest = dict(name=NAME, version=VERSION, description=desc)
    if client == 'codex':
        variable = 'PLUGIN_ROOT'
        manifest['hooks'] = './hooks/hooks.json'
        catalog = dest / '.agents/plugins/marketplace.json'
        market = dict(name=NAME, plugins=[dict(
            name=NAME, source=dict(source='local', path='./' + NAME),
            policy=dict(installation='AVAILABLE', authentication='ON_INSTALL'),
            category='Productivity',
        )])
    else:
        variable = 'CLAUDE_PLUGIN_ROOT'
        manifest['author'] = dict(name='vvkit')
        catalog = dest / '.claude-plugin/marketplace.json'
        market = dict(name=NAME, description=desc, owner=dict(name='vvkit'), plugins=[dict(
            name=NAME, source='./' + NAME, description=desc,
        )])
    if swift_testing_skill:
        # Both clients resolve the same checked-in adapter inside the plugin.
        # Claude discovers skills/ by convention; Codex needs a manifest entry.
        relative = Path('skills/writing-swift-tests/SKILL.md')
        source = ROOT / 'integrations' / relative
        if source.resolve() != source or not source.is_file():
            raise ValueError(f'Expected a regular skill file: {source}')
        (plugin / relative.parent).mkdir(parents=True)
        shutil.copy(source, plugin / relative)
        if client == 'codex':
            manifest['skills'] = './skills/'

    interpreter = shlex.quote(str(Path(sys.executable).resolve()))
    # Bind the event in the trusted manifest, not from user-controlled stdin.
    events = ('SessionStart', 'UserPromptSubmit', 'SubagentStart')
    hooks = {}
    for event in events:
        command = f'{interpreter} -I -S "${variable}/context.py" {event}'
        hooks[event] = [{'hooks': [dict(type='command', command=command, timeout=10)]}]
    write(plugin / 'hooks/hooks.json', {'hooks': hooks})
    write(plugin / f'.{client}-plugin/plugin.json', manifest)
    write(catalog, market)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('client', choices=['codex', 'claude', 'standalone'])
    parser.add_argument('destination', type=Path, help='new directory outside the checkout')
    parser.add_argument('--swift-testing-skill', action='store_true',
                        help='include the optional writing-swift-tests skill in a native plugin')
    args = parser.parse_args()
    if args.swift_testing_skill and args.client == 'standalone':
        parser.error('--swift-testing-skill requires codex or claude')
    destination = args.destination.absolute()
    if ROOT in destination.resolve().parents or ROOT == destination.resolve():
        parser.error('Choose an output outside the checkout')
    export(args.client, destination, swift_testing_skill=args.swift_testing_skill)
    print(destination)
