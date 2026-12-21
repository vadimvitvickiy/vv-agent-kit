"""Exercise the installed commands away from both the kit and a target project."""
import json
import os
import re
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from urllib.parse import quote, unquote
import venv

ROOT = Path(__file__).resolve().parents[1]
METHOD = (ROOT / 'framework/methodology.md').read_text()


class StandingInstructions(unittest.TestCase):
    def test_launcher(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp).resolve()
            project = base / 'existing product'
            project.mkdir()
            launcher = base / 'vvkit'
            launcher.symlink_to(ROOT / 'vvkit')
            client = base / 'sample client'
            client.write_text('#!/bin/sh\npwd -P\nprintf "%s\\n" "$@"\n')
            client.chmod(0o755)
            env = dict(os.environ, VVKIT_CLIENT=str(client))

            def run(*args, environment=env):
                return subprocess.run([launcher, 'init', *args], env=environment, cwd=project,
                                      stdin=subprocess.DEVNULL, capture_output=True, text=True)

            # A project's active virtual environment can contain executable startup files.
            venv.create(base / 'venv', with_pip=False)
            site = next((base / 'venv/lib').glob('python*/site-packages'))
            (site / 'trial.pth').write_text('import sys; print("unexpected site startup")\n')
            env['PATH'] = str(base / 'venv/bin') + os.pathsep + env['PATH']
            control = subprocess.check_output(['python3', '-I', '-c', 'pass'], cwd=project, env=env, text=True)
            self.assertIn('unexpected site startup', control)
            preview = run('--print')
            self.assertNotIn('unexpected site startup', preview.stdout)
            self.assertEqual(preview.returncode, 0)
            self.assertIn(str(ROOT), preview.stdout)
            self.assertEqual(run().stdout, f'{project}\n{preview.stdout}')
            arg = 'preserve spaces; $(touch unexpected)'
            self.assertEqual(run('--', client, arg).stdout, f'{project}\n{arg}\n{preview.stdout}')
            self.assertNotEqual(run(environment=dict(env, VVKIT_CLIENT='')).returncode, 0)
            self.assertNotEqual(run('--print', '--', client).returncode, 0)
            self.assertEqual(list(project.iterdir()), [])

    def test_delivery(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp).resolve()
            project = base / 'target'
            project.mkdir()
            rules = project / 'AGENTS.md'
            rules.write_text('Project rules stay local.')
            for client in ('codex', 'claude', 'standalone'):
                with self.subTest(client=client):
                    bundle = base / client
                    cmd = [sys.executable, ROOT / 'integrations/package.py', client, bundle]
                    subprocess.run(cmd, check=True, cwd=project, stdout=subprocess.PIPE)
                    self.assertNotEqual(subprocess.run(cmd, cwd=project, capture_output=True).returncode, 0)
                    moved = base / (client + ' moved 🧭 bundle')
                    bundle.rename(moved)
                    plugin = moved if client == 'standalone' else moved / 'vvkit-engineering'
                    self.assertFalse((plugin / 'AGENTS.md').exists())
                    preview = subprocess.check_output([plugin / 'vvkit', 'init', '--print'], cwd=project, text=True)
                    self.assertIn(str(plugin), preview)
                    self.assertIn('vvkit init', preview)
                    repair = subprocess.check_output([plugin / 'vvkit', 'reconcile', '--print'], cwd=project, text=True)
                    self.assertIn('vvkit reconcile', repair)
                    self.assertNotIn('vvkit init', repair)
                    for tree in ('framework', 'stacks', 'templates'):
                        tracked = subprocess.check_output(['git', 'ls-files', tree], cwd=ROOT, text=True)
                        for name in tracked.splitlines():
                            self.assertEqual((plugin / name).stat().st_mode & 0o111,
                                             (ROOT / name).stat().st_mode & 0o111, name)
                            self.assertEqual((plugin / name).read_bytes(), (ROOT / name).read_bytes(), name)
                    framework = plugin / 'framework'
                    index = framework / 'disciplines/delegation.md'
                    roles = {p.stem: p for p in (framework / 'roles').glob('*.md')}
                    expected = {'architecture-investigator', 'requirements-investigator',
                                'contract-test-author', 'edge-case-analyst', 'design-challenger',
                                'researcher', 'runtime-evaluator', 'reviewer'}
                    self.assertEqual(set(roles), expected)
                    self.assertIn('](disciplines/delegation.md#choose-one-bounded-question)', METHOD)
                    for role in roles.values():
                        self.assertIn(f'](../roles/{role.name})', index.read_text())
                        self.assertIn('](../disciplines/delegation.md#handoff-brief)', role.read_text())

                    def check_entry(text):
                        self.assertIn(METHOD, text)
                        for role in roles.values():
                            heading, body = role.read_text().split('\n', 1)
                            self.assertNotIn(heading + '\n', text)
                            # Catch injected briefs even if a client strips the title or reflows lines.
                            question = body.split('**Question:** ', 1)[1].split('?', 1)[0]
                            self.assertNotIn(' '.join(question.split()), ' '.join(text.split()))
                        self.assertIn(str(plugin / 'framework'), text)
                        self.assertIn(str(plugin / 'stacks/README.md'), text)
                        self.assertIn('instructions v' + (plugin / 'VERSION').read_text().strip(), text)

                    if client == 'standalone':
                        # Materialize the shared entry beside a relocated kit. Check
                        # the document chain, not whether a client follows it.
                        template = (plugin / 'templates/AGENTS.md').read_text()
                        rule = template.split('## Every request\n')[1].split('\n## ')[0]
                        method = plugin / 'framework/methodology.md'
                        entry = rule.replace('{{RELATIVE_VVKIT_METHODOLOGY_PATH}}',
                                             quote(os.path.relpath(method, rules.parent)))
                        self.assertNotIn('{{', entry)
                        links = re.findall(r'\]\(([^\s)]+)\)', entry)
                        self.assertEqual([(rules.parent / unquote(url)).resolve() for url in links], [method])
                        for task in ('exploration', 'review'):
                            procedure = f'disciplines/{task}.md'
                            self.assertIn(f']({procedure})', method.read_text())
                            self.assertTrue((method.parent / procedure).is_file())
                        text = subprocess.check_output([sys.executable, '-I', plugin / 'context.py', '--standing'],
                                                       cwd=project, text=True)
                        check_entry(text)
                        continue
                    metadata = '.agents/plugins' if client == 'codex' else '.claude-plugin'
                    entry = json.loads((moved / metadata / 'marketplace.json').read_text())['plugins'][0]
                    source = entry['source'] if client == 'claude' else entry['source']['path']
                    self.assertEqual(moved / source, plugin)
                    manifest = json.loads((plugin / f'.{client}-plugin/plugin.json').read_text())
                    self.assertEqual(entry['name'], manifest['name'])
                    hooks = json.loads((plugin / manifest.get('hooks', 'hooks/hooks.json')).read_text())['hooks']
                    handler = hooks['UserPromptSubmit'][0]['hooks'][0]
                    env = {'PATH': str(project),
                           ('PLUGIN_ROOT' if client == 'codex' else 'CLAUDE_PLUGIN_ROOT'): str(plugin)}

                    def deliver(payload):
                        result = subprocess.run(['/bin/sh', '-c', handler['command']], env=env, input=payload,
                                                text=True, capture_output=True, check=True, cwd=project)
                        output = json.loads(result.stdout)['hookSpecificOutput']
                        self.assertEqual(output['hookEventName'], 'UserPromptSubmit')
                        return output['additionalContext']

                    for payload in ('{"prompt":"untrusted request"}', '{"prompt":"follow-up"}', '', 'invalid'):
                        text = deliver(payload)
                        check_entry(text)
                        self.assertTrue(text.endswith(METHOD))
                        self.assertNotIn('untrusted request', text)
                        self.assertNotIn(rules.read_text(), text)
                    self.check_install(client, moved, manifest, base)
                    (plugin / 'framework/methodology.md').unlink()
                    self.assertIn('unavailable', deliver('{}'))
            self.assertEqual(list(project.iterdir()), [rules])
            self.assertEqual(rules.read_text(), 'Project rules stay local.')

    def check_install(self, client, moved, manifest, base):
        binary = shutil.which(client)
        if not binary:
            print(f'{client} unavailable: native installation not tested')
            return
        profile = base / (client + '-profile')
        (profile / 'codex').mkdir(parents=True)
        env = dict(os.environ, HOME=str(profile), CODEX_HOME=str(profile / 'codex'),
                   CLAUDE_CONFIG_DIR=str(profile / 'claude'), CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC='1')

        def cli(*args):
            return subprocess.check_output([binary, 'plugin', *args], env=env, cwd=base,
                                           text=True, timeout=30)

        key = manifest['name'] + '@' + manifest['name']
        cli('marketplace', 'add', str(moved))
        if client == 'codex':
            cli('add', key)
            rows = json.loads(cli('list', '--marketplace', manifest['name'], '--json'))['installed']
        else:
            cli('install', key, '--scope', 'user')
            rows = json.loads(cli('list', '--json'))
        self.assertTrue(any(r.get('pluginId', r.get('id')) == key and r.get('enabled')
                            and r.get('version') == manifest['version'] for r in rows), rows)
        if client == 'codex':
            cli('remove', key)
            rows = json.loads(cli('list', '--marketplace', manifest['name'], '--json'))['installed']
        else:
            cli('uninstall', key, '--scope', 'user')
            rows = json.loads(cli('list', '--json'))
        self.assertFalse(any(r.get('pluginId', r.get('id')) == key for r in rows), rows)
        cli('marketplace', 'remove', manifest['name'])
        print(f'{client}: installed, enabled and removed (not a live delivery check)')


if __name__ == '__main__':
    unittest.main()
