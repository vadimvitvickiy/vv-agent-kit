"""Local Codex CLI adapter. A fresh, private HOME per invocation; no shared profiles."""
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess as sp
import sys
import time

from bundle import ROOT

MODEL = 'gpt-6.2-sol'
EFFORT = 'high'


def execute(command, cwd, env, data='', timeout=25):
    with sp.Popen(command, cwd=cwd, env=env, stdin=sp.PIPE, stdout=sp.PIPE, stderr=sp.PIPE,
                  text=True, start_new_session=True) as process:
        try:
            out, err = process.communicate(data, timeout=timeout)
        except BaseException:
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            process.communicate()
            raise
        if process.returncode:
            raise RuntimeError(f'{Path(command[0]).name} exited {process.returncode}: {err[-600:]}')
        return out


def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, (list, dict)):
        for item in value if isinstance(value, list) else value.values():
            yield from strings(item)


class Session:
    def __init__(self, base, kit=None, instructions='', *, authenticate=True):
        self.cli = Path(shutil.which('codex') or 'codex').resolve(strict=True)
        self.work = base / 'product'
        self.work.mkdir()
        home = base / 'home'
        home.mkdir()
        temp = base / 'tmp'
        temp.mkdir()
        self.env = dict(HOME=str(home), CODEX_HOME=str(home), TMPDIR=str(temp),
                        PATH=f'{Path(sys.executable).parent}:/usr/bin:/bin', LANG='en_US.UTF-8')
        if authenticate:
            auth = Path(os.environ.get('CODEX_HOME', Path.home() / '.codex')) / 'auth.json'
            if not auth.is_file():
                raise RuntimeError('Expected existing file-based Codex login')
            (home / 'auth.json').symlink_to(auth.resolve())
        if instructions:
            (home / 'AGENTS.md').write_text(instructions)
        # workspace-write alone permits reading other checkouts and hidden graders.
        rules = {':minimal': 'read', self.cli.parent: 'read', Path(sys.executable).parent: 'read',
                 self.work: 'write', temp: 'write'}
        if kit:
            rules[kit] = 'read'
        config = ['default_permissions = "trial"', 'approval_policy = "never"',
                  'shell_environment_policy.inherit = "all"', '[permissions.trial.filesystem]']
        config.extend(f'{json.dumps(str(path))} = "{mode}"' for path, mode in rules.items())
        (home / 'config.toml').write_text('\n'.join(config) + '\n')
        self.settings = home / 'config.toml'
        self.kit = kit
        self.instructions = instructions

    def sandbox(self, args, data=''):
        return execute([self.cli, 'sandbox', '-P', 'trial', '--', *args], self.work, self.env, data)

    def preflight(self):
        prompt = execute([self.cli, 'debug', 'prompt-input', 'check'], self.work, self.env)
        project = (self.work / 'AGENTS.md').read_text().strip()
        visible = '\n'.join(text for text in strings(json.loads(prompt)))
        if project not in visible or (self.instructions and self.instructions not in visible):
            raise RuntimeError('Missing project or personal guidance')
        if not self.instructions and 'vvkit' in prompt.lower():
            raise RuntimeError('Unexpected baseline guidance')
        restricted = [self.settings, self.settings.parent / 'auth.json', ROOT / 'AGENTS.md']
        probe = ('import os,sys; assert os.access(".",os.W_OK); '
                 'assert not any(os.access(p,os.R_OK) for p in sys.argv[1:]); print("ok")')
        if self.sandbox([sys.executable, '-I', '-c', probe, *restricted]).strip() != 'ok':
            raise RuntimeError('Failed read isolation probe')
        if self.kit:
            self.sandbox(['/bin/sh', '-c', 'test -r "$1/START.md" && ! test -w "$1/START.md"',
                          'probe', self.kit])

    def run(self, request, timeout):
        self.preflight()
        cmd = [self.cli, 'exec', '--model', MODEL, '--effort', EFFORT, '--ephemeral',
               '--no-read-memories', '--no-subagents', '--web-search', 'disabled',
               '--skip-git-repo-check', '--json', '-']
        start = time.monotonic()
        events = execute(cmd, self.work, self.env, request, timeout)
        return parse(events), round(time.monotonic() - start, 2)


def parse(events):
    stream = [json.loads(line) for line in events.splitlines()]
    if not stream or stream[-1].get('type') != 'turn.completed':
        raise ValueError('Missing completed turn')
    items = [e['item'] for e in stream if e['type'] == 'item.completed']
    replies = [i['text'] for i in items if i['type'] == 'agent_message' and i.get('phase') in (None, 'final_answer') and i.get('text')]
    usage = stream[-1].get('usage') or {}
    if not replies or not all(isinstance(usage.get(k), int) for k in ('input_tokens', 'output_tokens')):
        raise ValueError('Missing agent reply or usage')
    return dict(answer=replies[-1], usage=stream[-1]['usage'],
                commands=[(i['command'], i.get('exit_code')) for i in items if i['type'] == 'command_execution'])
