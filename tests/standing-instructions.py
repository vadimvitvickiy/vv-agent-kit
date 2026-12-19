"""Exercise the installed commands away from both the kit and a target project."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
METHOD = (ROOT / 'framework/methodology.md').read_text()


class StandingInstructions(unittest.TestCase):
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
                    for tree in ('framework', 'stacks', 'templates'):
                        tracked = subprocess.check_output(['git', 'ls-files', tree], cwd=ROOT, text=True)
                        for name in tracked.splitlines():
                            self.assertEqual((plugin / name).stat().st_mode & 0o111,
                                             (ROOT / name).stat().st_mode & 0o111, name)
                            self.assertEqual((plugin / name).read_bytes(), (ROOT / name).read_bytes(), name)
                    def check_entry(text):
                        self.assertIn(METHOD, text)
                        self.assertIn(str(plugin / 'framework'), text)
                        self.assertIn(str(plugin / 'stacks/README.md'), text)
                        self.assertIn('instructions v' + (plugin / 'VERSION').read_text().strip(), text)

                    if client == 'standalone':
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
        print(f'{client}: installed and enabled (not a live delivery check)')


if __name__ == '__main__':
    unittest.main()
