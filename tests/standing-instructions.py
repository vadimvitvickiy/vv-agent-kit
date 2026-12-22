"""Exercise the installed commands away from both the kit and a target project."""
import json
import os
import re
import runpy
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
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

    def test_personal_only(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp).resolve()
            project = base / 'first/product'
            nested = project / 'src'
            nested.mkdir(parents=True)
            (project / '.git').mkdir()
            peer = base / 'second/product'
            peer.mkdir(parents=True)
            (peer / '.git').write_text('gitdir: ../external')
            (project / 'AGENTS.md').write_text('Existing team rules')
            home = base / 'developer'
            home.mkdir()
            tools = base / 'bin'
            tools.mkdir()
            for name in ('codex', 'claude', 'freehand'):
                client = tools / name
                client.write_text('#!/bin/sh\nprintf "client:%s:%s\\n" "$#" "$1"\n')
                client.chmod(0o755)
            env = dict(os.environ, HOME=str(home), PATH=str(tools) + os.pathsep + os.environ['PATH'])
            env.pop('VVKIT_HOME', None)

            def invoke(*args, cwd=nested, ok=True, **settings):
                result = subprocess.run([ROOT / 'vvkit', *args], env=dict(env, **settings), cwd=cwd,
                                        text=True, capture_output=True)
                self.assertEqual(result.returncode == 0, ok, result.stderr)
                return result.stdout.strip()

            note = Path(invoke('notes'))
            self.assertEqual(note, Path(invoke('notes', cwd=project)))
            self.assertNotEqual(note, Path(invoke('notes', cwd=peer)))
            self.assertNotEqual(note, Path(invoke('notes', HOME=str(base / 'other'))))
            invoke('init', '--with-notes', '--print', ok=False)
            invoke('init', '--shared', ok=False)
            self.assertEqual(list(home.iterdir()), [])
            invoke('notes', '--apply', VVKIT_HOME=str(project / 'hidden'), ok=False)
            for client, variable in [('codex', 'CODEX_HOME'), ('freehand', 'FREEHAND_HOME'),
                                     ('claude', 'CLAUDE_CONFIG_DIR')]:
                invoke('install', client, '--apply', ok=False, **{variable: str(project / 'hidden')})
            self.assertFalse((project / 'hidden').exists())
            invoke('notes', '--apply')
            self.assertEqual(note.stat().st_mode & 0o777, 0o600)
            note.write_text('private sentinel')
            invoke('notes', '--apply')
            self.assertEqual(note.read_text(), 'private sentinel')
            for action in ('init', 'reconcile', 'run'):
                self.assertNotIn(str(note), invoke(action, '--print'))
                prompt = invoke(action, '--with-notes', '--print')
                self.assertIn(str(note), prompt)
                self.assertNotIn('private sentinel', prompt)
            for client in ('claude', 'codex', 'freehand'):
                self.assertEqual(invoke('run', client), 'client:1:' + invoke('run', client, '--print'))
            self.assertEqual(invoke('run', 'freehand', '--print'), invoke('run'))
            invoke('notes', '--enable-auto')
            self.assertEqual(invoke('notes', '--discover'), '')
            invoke('notes', '--enable-auto', '--apply')
            self.assertEqual(json.loads(invoke('notes', '--discover', cwd=project)), str(note))
            self.assertEqual(invoke('notes', '--discover', cwd=peer), '')
            self.assertEqual(invoke('notes', '--discover', HOME=str(base / 'other')), '')
            self.assertIn(str(note), invoke('run', '--print'))
            self.assertNotIn('private sentinel', invoke('run', '--print'))
            redirect = tools / 'redirect'
            redirect.write_text('#!/bin/sh\ncd "$1" && printf "%s" "$2"\n')
            redirect.chmod(0o755)
            self.assertNotIn(str(note), invoke('init', '--', redirect, peer))
            note.write_text('replacement')
            self.assertEqual(invoke('notes', '--discover'), '')
            invoke('notes', '--disable-auto', '--apply')
            invoke('notes', '--enable-auto', '--apply')
            invoke('notes', '--disable-auto', '--apply')
            self.assertEqual(invoke('notes', '--discover'), '')
            self.assertEqual(note.read_text(), 'replacement')
            note.unlink()
            note.symlink_to(project / 'AGENTS.md')
            invoke('notes', '--apply', ok=False)
            invoke('run', '--with-notes', ok=False)
            self.assertEqual((project / 'AGENTS.md').read_text(), 'Existing team rules')
            self.assertEqual(sorted(p.name for p in project.rglob('*')), ['.git', 'AGENTS.md', 'src'])

    def test_knowledge_lifecycle(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp).resolve()
            checkout = base / 'product'
            nested = checkout / 'src'
            nested.mkdir(parents=True)
            (checkout / '.git').mkdir()
            other = base / 'worktree'
            other.mkdir()
            (other / '.git').write_text('gitdir: elsewhere')
            env = dict(os.environ, VVKIT_HOME=str(base / 'private'))

            def notes(*args, cwd=nested, data='', ok=True):
                result = subprocess.run([ROOT / 'vvkit', 'notes', *args], cwd=cwd, env=env,
                                        input=data, text=True, capture_output=True)
                self.assertEqual(result.returncode == 0, ok, result.stderr)
                return result.stdout.strip()

            def state(**kw):
                return json.loads(notes('--status', **kw))

            note = Path(notes())
            self.assertEqual(state(), {'mode': 'ask'})
            notes('--policy', 'maintain')
            self.assertFalse(note.parent.exists())
            notes('--default', 'session', '--apply')
            self.assertEqual(state(), {'mode': 'session'})
            notes('--policy', 'maintain', '--apply')
            initial = state(cwd=checkout)
            self.assertEqual(initial['mode'], 'maintain')
            self.assertFalse(note.exists())
            self.assertNotIn('path', initial)
            self.assertEqual(notes('--discover'), '')
            self.assertEqual(state(cwd=other), {'mode': 'session'})
            notes('--save', initial['revision'], data='First', ok=False)
            notes('--save', initial['revision'], '--apply', data='First')
            first = state()
            self.assertEqual(first['path'], str(note))
            self.assertEqual(note.stat().st_mode & 0o777, 0o600)
            notes('--save', initial['revision'], '--apply', data='Stale', ok=False)
            notes('--save', first['revision'], '--apply', data='   ', ok=False)
            self.assertEqual(note.read_text(), 'First')
            notes('--save', first['revision'], '--apply', data='Second')
            self.assertEqual(json.loads(notes('--discover')), str(note))
            self.assertNotIn('Second', notes('--status'))
            saved = state()['revision']
            notes('--policy', 'read', '--apply')
            self.assertEqual(state(), {'mode': 'read', 'path': str(note)})
            notes('--save', saved, '--apply', data='Third', ok=False)
            notes('--policy', 'session', '--apply')
            self.assertEqual(notes('--discover'), '')
            notes('--default', 'ask', '--apply')
            self.assertEqual(state(cwd=other), {'mode': 'ask'})
            self.assertEqual(state(), {'mode': 'session'})
            notes('--policy', 'maintain', '--apply')
            note.write_text('external change')
            self.assertEqual(state(), {'mode': 'stale'})
            notes('--save', saved, '--apply', data='Stale', ok=False)
            self.assertEqual(notes('--discover'), '')
            notes('--disable-auto', '--apply')
            notes('--enable-auto', '--apply')
            self.assertEqual(state()['mode'], 'reference')
            notes('--save', saved, '--apply', data='Third', ok=False)
            self.assertEqual(note.read_text(), 'external change')
            self.assertEqual(sorted(p.name for p in checkout.rglob('*')), ['.git', 'src'])

    def test_automatic_default(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp).resolve()
            project, peer, private = base / 'repo', base / 'other', base / 'private'
            for path in (project, peer):
                subprocess.check_call(['git', 'init', '-q', path])
            env = dict(os.environ, VVKIT_HOME=str(private))

            def notes(*args, cwd=project, ok=True, data=''):
                proc = subprocess.run([ROOT / 'vvkit', 'notes', *args], env=env, cwd=cwd,
                                      input=data, text=True, capture_output=True)
                self.assertEqual(proc.returncode == 0, ok, proc.stderr)
                return proc.stdout.strip()

            def status(cwd=project):
                return json.loads(notes('--status', cwd=cwd))

            notes('--default', 'maintain')
            self.assertFalse(private.exists())
            notes('--default', 'maintain', '--apply')
            self.assertEqual(status(base), {'mode': 'unavailable'})
            (base / 'ordinary').mkdir()
            self.assertEqual(status(base / 'ordinary'), {'mode': 'ask'})
            (base / 'ordinary/.git').mkdir()
            self.assertEqual(status(base / 'ordinary'), {'mode': 'ask'})
            first = status()
            self.assertEqual(first['mode'], 'maintain')
            self.assertEqual(first['source'], 'default')
            self.assertNotIn('path', first)
            self.assertNotEqual(first['revision'], status(peer)['revision'])
            self.assertFalse((private / 'projects').exists())
            notes('--save', first['revision'], '--apply', cwd=peer, data='wrong', ok=False)
            self.assertFalse((private / 'projects').exists())
            notes('--save', first['revision'], '--apply', data='first')
            saved = status()
            note = Path(saved['path'])
            self.assertEqual(note.read_text(), 'first')
            self.assertEqual(json.loads(notes('--discover')), str(note))
            notes('--save', saved['revision'], '--apply', data='second')
            last = status()['revision']
            notes('--default', 'session', '--apply')
            self.assertEqual(status(), {'mode': 'session'})
            self.assertEqual(notes('--discover'), '')
            notes('--save', last, '--apply', data='stale', ok=False)
            notes('--default', 'maintain', '--apply')
            self.assertEqual(status()['path'], str(note))
            notes('--save', last, '--apply', data='stale', ok=False)
            self.assertEqual(note.read_text(), 'second')
            notes('--policy', 'read', '--apply')
            self.assertEqual(status()['mode'], 'read')
            self.assertNotIn('revision', status())
            notes('--policy', 'session', '--apply')
            self.assertEqual(status(), {'mode': 'session'})
            prior = status(peer)['revision']
            notes('--disable-auto', '--apply', cwd=peer)
            self.assertEqual(status(peer), {'mode': 'session'})
            notes('--policy', 'inherit', '--apply', cwd=peer)
            self.assertEqual(status(peer)['mode'], 'maintain')
            notes('--save', prior, '--apply', cwd=peer, data='stale', ok=False)
            self.assertNotIn('path', status(peer))
            notes('--save', status(peer)['revision'], '--apply', cwd=peer, data='fresh')
            self.assertEqual(Path(status(peer)['path']).read_text(), 'fresh')
            notes('--default', 'session', '--apply')
            notes('--policy', 'ask', '--apply', cwd=peer)
            notes('--default', 'maintain', '--apply')
            self.assertEqual(status(peer), {'mode': 'ask'})
            self.assertEqual(status(), {'mode': 'session'})
            self.assertEqual(list(project.iterdir()), [project / '.git'])

    def test_inherit_manual_notebook(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp).resolve()
            project = base / 'repo'
            subprocess.check_call(['git', 'init', '-q', project])
            env = dict(os.environ, VVKIT_HOME=str(base / 'private'))
            def run(*args):
                return subprocess.check_output([ROOT / 'vvkit', 'notes', *args], cwd=project,
                                               env=env, text=True).strip()
            run('--default', 'maintain', '--apply')
            run('--policy', 'inherit', '--apply')
            note = Path(run('--apply'))
            self.assertTrue(note.is_file())
            self.assertEqual(json.loads(run('--status')), {'mode': 'ask'})
            run('--policy', 'inherit', '--apply')
            run('--enable-auto', '--apply')
            self.assertEqual(json.loads(run('--status')), {'mode': 'reference', 'path': str(note)})

    def test_automatic_default_preserves_prior_choices(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp).resolve()
            env = dict(os.environ, VVKIT_HOME=str(base / 'private'))
            def run(project, *args):
                return subprocess.check_output([ROOT / 'vvkit', 'notes', *args], text=True,
                                               cwd=project, env=env).strip()
            for choice in ('manual', 'reference', 'read', 'maintain', 'session'):
                project = base / choice
                subprocess.check_call(['git', 'init', '-q', project])
                run(project, '--apply')
                if choice == 'reference':
                    run(project, '--enable-auto', '--apply')
                elif choice != 'manual':
                    run(project, '--policy', choice, '--apply')
            run(base / 'manual', '--default', 'maintain', '--apply')
            for choice in ('manual', 'reference', 'read', 'maintain', 'session'):
                result = json.loads(run(base / choice, '--status'))
                self.assertEqual(result['mode'], 'ask' if choice == 'manual' else choice)
                if choice == 'manual':
                    self.assertNotIn('path', result)
            run(base / 'manual', '--default', 'session', '--apply')
            self.assertEqual(json.loads(run(base / 'maintain', '--status'))['mode'], 'maintain')

    def test_knowledge_isolation(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp).resolve()
            project = base / 'checkout'
            project.mkdir()
            (project / '.git').mkdir()
            env = dict(os.environ, VVKIT_HOME=str(base / 'private'))
            args = [ROOT / 'vvkit', 'notes']
            def run(*flags):
                return subprocess.check_output(args + list(flags), cwd=project, env=env, text=True).strip()
            def status():
                return json.loads(run('--status'))
            note = Path(run())
            run('--policy', 'maintain', '--apply')
            revision = status()['revision']
            writers = [subprocess.Popen(args + ['--save', revision, '--apply'], stdin=subprocess.PIPE,
                                       cwd=project, env=env, stderr=subprocess.PIPE, text=True) for _ in range(2)]
            results = []
            for i, writer in enumerate(writers):
                writer.stdin.write(f'writer {i}')
                writer.stdin.close()
            for writer in writers:
                results.append(writer.wait(timeout=10))
                writer.stderr.close()
            self.assertEqual(sorted(results), [0, 2])
            self.assertEqual(note.read_text(), f'writer {results.index(0)}')
            self.assertEqual(status()['path'], str(note))
            project.rename(base / 'previous')
            project.mkdir()
            (project / '.git').mkdir()
            self.assertEqual(status(), {'mode': 'stale'})
            self.assertEqual(run('--discover'), '')
            run('--policy', 'read', '--apply')
            marker = note.with_name('.discover')
            for path in (marker, note):
                link = base / 'second-link'
                os.link(path, link)
                self.assertEqual(status(), {'mode': 'unavailable'})
                link.unlink()
                path.rename(link)
                path.symlink_to(link)
                self.assertEqual(status(), {'mode': 'unavailable'})
                path.unlink()
                link.rename(path)
                run('--policy', 'read', '--apply')
            marker.write_text('broken')
            self.assertEqual(status(), {'mode': 'unavailable'})
            self.assertEqual(run('--discover'), '')
            self.assertEqual(list(project.iterdir()), [project / '.git'])

    def test_git_pointer_and_discovery_race(self):
        import fcntl
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp).resolve()
            project = base / 'linked'
            project.mkdir()
            pointer = project / '.git'
            pointer.write_text('gitdir: ../one')
            env = dict(os.environ, VVKIT_HOME=str(base / 'private'))
            def run(*flags, ok=True):
                result = subprocess.run([ROOT / 'vvkit', 'notes', *flags], cwd=project, env=env,
                                        input='should not persist', capture_output=True, text=True)
                self.assertEqual(result.returncode == 0, ok, result.stderr)
                return result.stdout.strip()
            note = Path(run())
            run('--policy', 'maintain', '--apply')
            revision = json.loads(run('--status'))['revision']
            fd = os.open(note.parent, os.O_RDONLY | os.O_DIRECTORY)
            try:
                fcntl.flock(fd, fcntl.LOCK_EX)
                self.assertEqual(json.loads(run('--status')), {'mode': 'unavailable'})
                self.assertEqual(run('--discover'), '')
            finally:
                os.close(fd)
            inode = pointer.stat().st_ino
            pointer.write_text('gitdir: ../two')
            self.assertEqual(pointer.stat().st_ino, inode)
            self.assertEqual(json.loads(run('--status')), {'mode': 'stale'})
            run('--save', revision, '--apply', ok=False)
            self.assertFalse(note.exists())

            # Losing identity evidence must never prevent revocation.
            moved = project / '.git-real'
            for choice in [('--disable-auto',), ('--policy', 'ask'), ('--policy', 'session')]:
                run('--policy', 'maintain', '--apply')
                pointer.rename(moved)
                pointer.symlink_to(moved)
                self.assertEqual(run('--discover'), '')
                run(*choice, '--apply')
                pointer.unlink()
                moved.rename(pointer)
                self.assertNotIn('revision', json.loads(run('--status')))
            pointer.write_bytes(b'gitdir: ' + b'x' * 8192)
            run('--policy', 'maintain', '--apply', ok=False)

    def test_same_tick_git_pointer(self):
        identity = runpy.run_path(str(ROOT / 'integrations/notes.py'))['identity']
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            pointer = root / '.git'
            pointer.write_text('gitdir: ../one')
            info = pointer.lstat()
            original = Path.lstat
            with patch.object(Path, 'lstat', lambda p: info if p == pointer else original(p)):
                before = identity(root, root / 'missing')
                pointer.write_text('gitdir: ../two')
                self.assertNotEqual(before, identity(root, root / 'missing'))

    def test_same_tick_notebook_edit(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp).resolve()
            project = base / 'project'
            project.mkdir()
            module = runpy.run_path(str(ROOT / 'integrations/notes.py'))
            with patch.dict(os.environ, VVKIT_HOME=str(base / 'private')), patch.object(Path, 'cwd', return_value=project):
                root, note = module['location'](create=True)
                marker = note.with_name('.discover')
                note.write_text('before')
                note.chmod(0o600)
                info = note.lstat()
                original = Path.lstat
                with patch.object(Path, 'lstat', lambda p: info if p == note else original(p)):
                    module['configure'](marker, None, module['approval'](root, note, 'maintain', '0' * 32))
                    with patch.dict(module['status'].__globals__, notebook_digest=lambda p: self.fail('unexpected read')):
                        revision = module['status']()['revision']
                        self.assertIn(str(note), module['context'](ROOT))
                    note.write_text('manual')
                    with self.assertRaisesRegex(ValueError, 'contents changed'):
                        module['save'](root, note, revision, b'update')
                    self.assertEqual(note.read_text(), 'manual')

    def test_interrupted_knowledge_save(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp).resolve()
            project = base / 'project'
            project.mkdir()
            module = runpy.run_path(str(ROOT / 'integrations/notes.py'))
            with patch.dict(os.environ, VVKIT_HOME=str(base / 'private')), patch.object(Path, 'cwd', return_value=project):
                root, note = module['location'](create=True)
                marker = note.with_name('.discover')
                module['configure'](marker, None, module['approval'](root, note, 'maintain', '0' * 32))
                revision = module['status']()['revision']
                with patch.dict(module['save'].__globals__, configure=lambda *a: sys.exit(1)):
                    with self.assertRaises(SystemExit):
                        module['save'](root, note, revision, b'preserved')
                self.assertEqual(note.read_text(), 'preserved')
                self.assertEqual(module['status'](), {'mode': 'stale'})
                with self.assertRaises(ValueError):
                    module['save'](root, note, revision, b'overwrite')
                self.assertEqual(note.read_text(), 'preserved')

    def test_recovery(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            kit = base / 'moved kit'
            subprocess.check_output([sys.executable, ROOT / 'integrations/package.py', 'standalone', kit])
            project = base / 'product'
            project.mkdir()
            method = kit / 'framework/methodology.md'
            client = base / 'unexpected'
            client.write_text('#!/bin/sh\ntouch launched\n')
            client.chmod(0o755)

            def recover(*args):
                return subprocess.run([kit / 'vvkit', 'recover', *args], cwd=project,
                                      env=dict(os.environ, VVKIT_CLIENT=str(client)),
                                      text=True, capture_output=True)

            result = recover()
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn(str(method), result.stdout)
            self.assertIn('Restore guidance only', result.stdout)
            self.assertEqual(recover('--print').stdout, result.stdout)
            self.assertNotEqual(recover('--', client).returncode, 0)
            method.write_text('   ')
            self.assertNotEqual(recover().returncode, 0)
            method.unlink()
            self.assertNotEqual(recover().returncode, 0)
            self.assertEqual(list(project.iterdir()), [])

    def test_interrupted_skill_update(self):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp).resolve()
            entry = home / 'AGENTS.md'
            entry.write_text('Personal guidance')
            kit = home / 'kit'
            subprocess.run([sys.executable, ROOT / 'integrations/package.py', 'standalone', kit],
                           check=True, stdout=subprocess.PIPE)
            manager = runpy.run_path(str(kit / 'manage.py'))['manage']
            replace = manager.__globals__['replace']

            def interrupted(path, before, after):
                if path == entry:
                    raise KeyboardInterrupt
                replace(path, before, after)

            with patch.dict(os.environ, FREEHAND_HOME=str(home)), patch('builtins.print'):
                for action in ('install', 'uninstall'):
                    with patch.dict(manager.__globals__, replace=interrupted):
                        with self.assertRaises(KeyboardInterrupt):
                            manager('freehand', action, True)
                    skill = home / 'skills/vvkit/SKILL.md'
                    if action == 'install':
                        content = skill.read_bytes()
                        skill.write_text('Personal edits')
                        with self.assertRaises(ValueError):
                            manager('freehand', action, True)
                        self.assertEqual(skill.read_text(), 'Personal edits')
                        skill.write_bytes(content)
                    manager('freehand', action, True)
                    self.assertFalse((home / '.vvkit-skill-pending').exists())
                self.assertEqual(entry.read_text(), 'Personal guidance')

    def test_interrupted_knowledge_skill(self):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp).resolve()
            kit = home / 'kit'
            subprocess.check_output([sys.executable, ROOT / 'integrations/package.py', 'standalone', kit])
            manager = runpy.run_path(str(kit / 'manage.py'))['manage']
            replace = manager.__globals__['replace']
            with patch.dict(os.environ, FREEHAND_HOME=str(home)), patch('builtins.print'):
                for stop in (home / 'skills/vvkit/SKILL.md', home / 'AGENTS.md'):
                    def interrupted(path, before, after):
                        replace(path, before, after)
                        if path == stop:
                            raise KeyboardInterrupt
                    for action in ('install', 'uninstall'):
                        with patch.dict(manager.__globals__, replace=interrupted):
                            with self.assertRaises(KeyboardInterrupt):
                                manager('freehand', action, True)
                        manager('freehand', action, True)
                        self.assertFalse((home / '.vvkit-skill-pending').exists())
                    self.assertFalse((home / 'skills/vvkit-knowledge/SKILL.md').exists())

    def test_interrupted_legacy_uninstall(self):
        import hashlib
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp).resolve()
            manager = runpy.run_path(str(ROOT / 'integrations/manage.py'))['manage']
            replace = manager.__globals__['replace']
            meta = dict(client='freehand', root=str(home), version='1.11.1', created=True, recovery='restore-only')
            body = f'<!-- {json.dumps(meta)} -->\nApply vvkit personally.\n'
            entry = home / 'AGENTS.md'
            entry.write_text(f'<!-- vvkit:begin {hashlib.sha256(body.encode()).hexdigest()} -->\n{body}<!-- vvkit:end -->\n')
            recovery = home / 'skills/vvkit/SKILL.md'
            recovery.parent.mkdir(parents=True)
            recovery.write_text(manager.__globals__['recovery'](home / 'framework/methodology.md'))
            unrelated = home / 'skills/vvkit-knowledge/SKILL.md'
            unrelated.parent.mkdir()
            unrelated.write_text('personal skill')
            def interrupted(path, before, after):
                replace(path, before, after)
                if path.name == '.vvkit-skill-pending':
                    raise KeyboardInterrupt
            with patch.dict(os.environ, FREEHAND_HOME=str(home)), patch('builtins.print'):
                with patch.dict(manager.__globals__, replace=interrupted):
                    with self.assertRaises(KeyboardInterrupt):
                        manager('freehand', 'uninstall', True)
                manager('freehand', 'uninstall', True)
                self.assertEqual(unrelated.read_text(), 'personal skill')
                self.assertFalse(entry.exists())
                self.assertFalse(recovery.exists())
                self.assertFalse((home / '.vvkit-skill-pending').exists())

    def test_legacy_recovery(self):
        import hashlib
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp).resolve()
            kit = home / 'kit'
            subprocess.check_output([sys.executable, ROOT / 'integrations/package.py', 'standalone', kit])
            manager = runpy.run_path(str(kit / 'manage.py'))['manage']
            entry = home / 'AGENTS.md'
            skill = home / 'skills/vvkit/SKILL.md'
            with patch.dict(os.environ, FREEHAND_HOME=str(home)), patch('builtins.print'):
                manager('freehand', 'install', True)
                fresh = skill.read_text()
                self.assertIn('Restore guidance only', fresh)
                body = entry.read_text().split(' -->\n', 1)[1].split('<!-- vvkit:end')[0]
                body = body.replace(', "recovery": "restore-only"', '')
                checksum = hashlib.sha256(body.encode()).hexdigest()
                entry.write_text(f'<!-- vvkit:begin {checksum} -->\n{body}<!-- vvkit:end -->\nPersonal')
                legacy = fresh.split('Restore guidance only.')[0] + 'Resume the requested task only.\n'
                skill.write_text(legacy + 'personal')
                with self.assertRaises(ValueError):
                    manager('freehand', 'update', True)
                skill.write_text(legacy)
                manager('freehand', 'update', True)
                self.assertEqual(skill.read_text(), fresh)
                manager('freehand', 'uninstall', True)
                self.assertEqual(entry.read_text(), 'Personal')

    def test_portable_removal_with_abandoned_cache(self):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp).resolve()
            env = dict(os.environ, CODEX_HOME=temp)
            entry = home / 'AGENTS.md'
            entry.write_text('Existing rules')
            subprocess.check_output([ROOT / 'vvkit', 'install', 'codex', '--apply'], env=env)
            cache = home / 'plugins/cache/vvkit-engineering/vvkit-engineering'
            cache.mkdir(parents=True)
            subprocess.check_output([ROOT / 'vvkit', 'uninstall', 'codex', '--apply'], env=env)
            self.assertEqual(entry.read_text(), 'Existing rules')
            self.assertTrue(cache.exists())

    def test_exclusive_publication(self):
        manager = runpy.run_path(str(ROOT / 'integrations/manage.py'))
        publish = manager['publish_file']
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp).resolve()
            receipt = home / '.vvkit-skill-pending'
            def stop_after_publish(source, dest):
                publish(source, dest)
                raise KeyboardInterrupt
            with patch.dict(manager['replace'].__globals__, publish_file=stop_after_publish):
                with self.assertRaises(KeyboardInterrupt):
                    manager['replace'](receipt, None, 'pending')
            self.assertEqual(manager['read'](receipt), 'pending')
            other = home / 'other'
            other.write_text('other')
            with self.assertRaises(FileExistsError):
                publish(other, receipt)
            self.assertEqual(receipt.read_text(), 'pending')

    def test_portable_boundaries(self):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp).resolve()
            env = dict(os.environ, FREEHAND_HOME=str(home))
            def apply(action, ok=False):
                cmd = [ROOT / 'vvkit', action, 'freehand']
                if action != 'status':
                    cmd.append('--apply')
                result = subprocess.run(cmd, capture_output=True, env=env)
                self.assertEqual(result.returncode == 0, ok, result.stderr)
            nested = home / 'skills/.git'
            nested.mkdir(parents=True)
            apply('install')
            self.assertFalse((home / 'vvkit').exists())
            nested.rmdir()
            apply('install', True)
            entry = home / 'AGENTS.md'
            original = entry.read_bytes()
            (home / '.git').mkdir()
            apply('uninstall')
            self.assertEqual(entry.read_bytes(), original)
            (home / '.git').rmdir()
            launcher, = (home / 'vvkit').glob('*/vvkit')
            for name in ('notes.py', 'framework/disciplines/knowledge.md'):
                resource = launcher.parent / name
                saved = resource.read_bytes()
                resource.unlink()
                apply('status')
                resource.write_bytes(saved)
                apply('status', True)
            original_launcher = launcher.with_suffix('.original')
            launcher.rename(original_launcher)
            launcher.symlink_to('/bin/true')
            apply('status')
            apply('update')
            launcher.unlink()
            original_launcher.rename(launcher)
            launcher.chmod(0o600)
            apply('status')
            apply('update')
            launcher.chmod(0o755)
            (launcher.parent / 'framework/methodology.md').write_text('   ')
            apply('status')
            apply('update')

    def test_interrupted_snapshot(self):
        publish = runpy.run_path(str(ROOT / 'integrations/manage.py'))['publish_snapshot']
        with tempfile.TemporaryDirectory() as temp:
            parent = Path(temp).resolve() / 'vvkit'
            old = parent / 'old'
            old.mkdir(parents=True)
            (old / 'VERSION').write_text('old')
            root = parent / 'new'

            def interrupted(client, destination):
                destination.mkdir()
                (destination / 'partial').touch()
                raise OSError('interrupted')

            with self.assertRaisesRegex(OSError, 'interrupted'):
                publish(root, interrupted)
            self.assertEqual(list(parent.iterdir()), [old])
            publish(root, lambda client, destination: shutil.copytree(old, destination))
            self.assertEqual((root / 'VERSION').read_text(), 'old')
            self.assertEqual((old / 'VERSION').read_text(), 'old')

    def test_portable_install(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            project = base / 'small project'
            project.mkdir()
            (project / 'example.py').write_text('answer = 42\n')
            bundle = base / 'bundle'
            subprocess.run([sys.executable, ROOT / 'integrations/package.py', 'standalone', bundle],
                           check=True, stdout=subprocess.PIPE)
            for client, variable, filename in [('freehand', 'FREEHAND_HOME', 'AGENTS.md'),
                                               ('codex', 'CODEX_HOME', 'AGENTS.md'),
                                               ('claude', 'CLAUDE_CONFIG_DIR', 'CLAUDE.md')]:
                home = base / client
                home.mkdir()
                entry = home / filename
                original = b'Existing rules\r\nNo trailing newline'
                entry.write_bytes(original)
                env = dict(os.environ, HOME=str(base), **{variable: str(home)})

                def run(action, apply=False, ok=True, kit=ROOT):
                    cmd = [kit / 'vvkit', action, client] + (['--apply'] if apply else [])
                    result = subprocess.run(cmd, cwd=project, env=env, text=True, capture_output=True)
                    self.assertEqual(result.returncode == 0, ok, result.stderr)
                    return result.stdout

                run('install')
                self.assertEqual(entry.read_bytes(), original)
                self.assertEqual(list(home.iterdir()), [entry])
                run('install', True)
                installed = entry.read_bytes()
                self.assertTrue(installed.endswith(original))
                backup, = home.glob(f'.{filename}.vvkit-*.bak')
                self.assertEqual(backup.read_bytes(), original)
                self.assertEqual(backup.stat().st_mode & 0o077, 0)
                if client == 'freehand':
                    shared = dict(env, CODEX_HOME=str(home))
                    wrong = subprocess.run([ROOT / 'vvkit', 'uninstall', 'codex', '--apply'],
                                           cwd=project, env=shared, text=True, capture_output=True)
                    self.assertNotEqual(wrong.returncode, 0)
                    self.assertIn('owned by another', wrong.stderr)
                    self.assertEqual(entry.read_bytes(), installed)
                self.assertIn('live activation unverified', run('status'))
                run('install', True)
                self.assertEqual(entry.read_bytes(), installed)
                run('update', True, kit=bundle)
                self.assertIn(str(bundle), run('status'))
                run('update', True)  # reuse the previously exported checkout snapshot
                self.assertEqual(entry.read_bytes(), installed)
                updated = entry.read_bytes()
                entry.write_bytes(updated.replace(b'Apply vvkit', b'Edited block'))
                run('uninstall', True, ok=False)
                self.assertIn(b'Edited block', entry.read_bytes())
                entry.write_bytes(updated + b'\nUser addition')
                skill = home / 'skills/vvkit/SKILL.md'
                knowledge = home / 'skills/vvkit-knowledge/SKILL.md'
                self.assertEqual(knowledge.is_file(), client == 'freehand')
                if knowledge.is_file():
                    body = knowledge.read_bytes()
                    self.assertIn(b'notes --status', body)
                    knowledge.write_bytes(body + b'private edit')
                    for action in ['update', 'uninstall']:
                        run(action, True, ok=False)
                    self.assertEqual(knowledge.read_bytes(), body + b'private edit')
                    knowledge.write_bytes(body)
                self.assertEqual(skill.is_file(), client == 'freehand')
                run('uninstall', True)
                self.assertFalse(skill.exists())
                self.assertFalse(knowledge.exists())
                self.assertEqual(entry.read_bytes(), original + b'\nUser addition')
                entry.unlink()
                entry.symlink_to(project / 'example.py')
                run('install', True, ok=False)
                self.assertTrue(entry.is_symlink())
            self.assertEqual((project / 'example.py').read_text(), 'answer = 42\n')

    def test_inventory(self):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp).resolve()
            name = 'vvkit-engineering'
            key = name + '@' + name
            cache = home / 'plugins/cache' / name / name / '1.6.1'
            (cache / 'framework').mkdir(parents=True)
            method = cache / 'framework/methodology.md'
            method.write_text('fixture')
            (cache / 'VERSION').write_text('1.6.1')
            config = home / 'config.toml'
            config.write_text(f'[marketplaces.vvkit-engineering]\n[plugins."{key}"]\nenabled = false\n')
            entry = home / 'AGENTS.md'
            entry.write_text(f'vvkit: `{method}`')

            def check(expected, client='codex', action='status', ok=True):
                env = dict(os.environ, CODEX_HOME=temp, CLAUDE_CONFIG_DIR=temp)
                cmd = [ROOT / 'vvkit', action, client]
                if action != 'status':
                    cmd.append('--apply')
                result = subprocess.run(cmd, env=env, text=True, capture_output=True)
                self.assertEqual(result.returncode == 0, ok, result.stderr)
                self.assertIn(expected, result.stdout + result.stderr)

            initial = config.read_text()
            config.write_text(initial.replace(']\n[plugins', ']\nsource_type = "local"\nsource = "."\n[plugins'))
            check('absolute marketplace', ok=False)
            layout = home / 'vvkit-native/1.6.1'
            layout.mkdir(parents=True)
            (layout / name).symlink_to(cache, target_is_directory=True)
            config.write_text(config.read_text().replace('source = "."', f'source = "{layout}"'))
            check('personal destination', ok=False)
            config.write_text(config.read_text().replace(str(layout), '/proc/self/cwd'))
            check('outside the managed layout', ok=False)
            config.write_text(initial)
            check('Configured enabled = false')
            check('update available from this kit')
            check('do not overlay', action='install', ok=False)
            self.assertEqual(entry.read_text(), f'vvkit: `{method}`')
            entry.write_text(f'vvkit: `{home}/missing/framework/methodology.md`')
            check('stale manual', ok=False)
            entry.write_text('<!-- vvkit:begin incomplete')
            check('both managed and native', ok=False)
            config.write_text('[marketplaces.vv-agent-kit-codex]')
            check('legacy', ok=False)
            (home / 'plugins/installed_plugins.json').write_text(json.dumps({
                'plugins': {key: [{'installPath': str(cache), 'scope': 'user'}]}}))
            registry = home / 'plugins/installed_plugins.json'
            valid = registry.read_text()
            registry.write_text(valid.replace('"user"', '"project"'))
            check('only personal', 'claude', ok=False)
            registry.write_text(valid)
            check('Native cache v1.6.1', 'claude')
            method.unlink()
            check('unavailable', 'claude', ok=False)

    @unittest.skipUnless(shutil.which('codex'), 'Codex unavailable')
    def test_native_switch(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp).resolve()
            home = base / 'codex'
            env = dict(os.environ, HOME=temp, CODEX_HOME=str(home))
            name = 'vvkit-engineering'
            current = runpy.run_path(str(ROOT / 'integrations/package.py'))['VERSION']
            old = home / 'vvkit-native/1.6.1'
            new = old.parent / current
            baseline = base / 'baseline'
            subprocess.check_call(['git', 'clone', '-q', '--shared', '--no-checkout', ROOT, baseline])
            subprocess.check_call(['git', 'checkout', '-q', '--detach',
                                   '36d6e992a71d3ae254230d30d9d79c72ed4d0637'], cwd=baseline)
            subprocess.check_call([sys.executable, baseline / 'integrations/package.py', 'codex', old,
                                   '--swift-testing-skill'], stdout=subprocess.DEVNULL)
            self.assertEqual((old / name / 'VERSION').read_text().strip(), '1.6.1')
            config = home / 'config.toml'
            config.write_text('# personal settings\n[features]\nmemories = false\n')
            for args in [('marketplace', 'add', str(old)), ('add', name + '@' + name)]:
                subprocess.check_output(['codex', 'plugin', *args], env=env, cwd=base, timeout=30)
            before = config.read_text()
            entry = home / 'AGENTS.md'
            fallback = f'Personal rule\nvvkit `{old}/{name}/framework/methodology.md`\n'
            entry.write_text(fallback)

            def update(*flags, ok=True):
                result = subprocess.run([ROOT / 'vvkit', 'update', 'codex', *flags], cwd=base,
                                        env=env, capture_output=True, text=True, timeout=45)
                self.assertEqual(result.returncode == 0, ok, result.stderr)
                return result.stdout + result.stderr

            update('--switch-native')
            self.assertFalse(new.exists())
            update('--apply')
            self.assertTrue((new / name / 'skills/writing-swift-tests/SKILL.md').exists())
            self.assertEqual(config.read_text(), before)
            self.assertEqual(entry.read_text(), fallback)
            extra = new / 'unexpected'
            extra.touch()
            update('--switch-native', ok=False)
            update('--switch-native', '--apply', ok=False)
            self.assertEqual(config.read_text(), before)
            extra.unlink()
            catalog = old / '.agents/plugins/marketplace.json'
            saved = catalog.read_text()
            catalog.write_text(saved.replace('AVAILABLE', 'NOT_AVAILABLE'))
            update('--switch-native', ok=False)
            update('--switch-native', '--apply', ok=False)
            self.assertEqual(config.read_text(), before)
            catalog.write_text(saved)
            config.write_text(before.replace('enabled = true', 'enabled = false'))
            update('--switch-native', '--apply', ok=False)
            self.assertNotIn(str(new), config.read_text())
            config.write_text(before)
            # Stop between CLI operations; neither a missing registration nor
            # a new source with the old cache is a successful installation.
            def market(action, source):
                subprocess.check_output(['codex', 'plugin', 'marketplace', action, str(source)],
                                        env=env, cwd=base, timeout=30)
            market('remove', name)
            self.assertIn('missing or unfamiliar', update('--apply', ok=False))
            market('add', new)
            self.assertIn('marketplace and cache differ', update('--apply', ok=False))
            self.assertEqual(entry.read_text(), fallback)
            market('remove', name)
            market('add', old)
            before = config.read_text()
            cache = home / 'plugins/cache' / name / name
            second = cache / old.name / 'framework/methodology.md'
            entry.write_text(fallback + f'Also `{second}`')
            self.assertIn('ambiguous', update('--switch-native', '--apply', ok=False))
            self.assertEqual(config.read_text(), before)
            entry.write_text(fallback)
            receipt = home / '.vvkit-codex-pending'
            # Interrupt immediately before and immediately after the real CLI
            # replaces the cache. Neither failure should rewrite the fallback.
            tools = base / 'bin'
            tools.mkdir()
            wrapper = tools / 'codex'
            env['REAL_CODEX'] = shutil.which('codex')
            env['PATH'] = str(tools) + os.pathsep + env['PATH']
            wrapper.write_text('''#!/bin/sh
if [ "$2" = add ]; then
  if [ "$FAIL" = before ]; then exit 7; fi
  "$REAL_CODEX" "$@" || exit 8
  exit 9
fi
exec "$REAL_CODEX" "$@"
''')
            wrapper.chmod(0o755)
            for phase in ('before', 'after'):
                env['FAIL'] = phase
                update('--switch-native', '--apply', ok=False)
                self.assertTrue(receipt.is_file())
                self.assertEqual((cache / current).is_dir(), phase == 'after')
                self.assertEqual(entry.read_text(), fallback)
                changed = config.read_text()
                self.assertEqual(changed, before.replace(str(old), str(new)))
                for path, prior in ((entry, fallback), (config, changed)):
                    path.write_text(prior + '# later edit')
                    self.assertIn('inputs changed', update('--switch-native', '--apply', ok=False))
                    self.assertEqual(path.read_text(), prior + '# later edit')
                    path.write_text(prior)
                update('--switch-native')
                self.assertTrue(receipt.is_file())
            wrapper.unlink()
            self.assertIn('plugin verified', update('--switch-native', '--apply'))
            self.assertEqual(entry.read_text(), fallback.replace(str(old), str(new)))
            self.assertEqual(config.read_text(), before.replace(str(old), str(new)))
            self.assertTrue((old / name / 'VERSION').is_file())
            self.assertFalse(receipt.exists())
            self.assertIn('Already at this version', update('--switch-native', '--apply'))
            installed = config.read_text()
            wrapper.write_text('''#!/bin/sh
"$REAL_CODEX" "$@" || exit 1
printf '# unexpected change\\n' >> "$CODEX_HOME/config.toml"
''')
            wrapper.chmod(0o755)
            self.assertIn('settings changed', update('--switch-native', '--apply', ok=False))
            self.assertTrue(any(f.read_text() == installed for f in home.glob('.config.toml.vvkit-*.bak')))
            wrapper.unlink()
            config.write_text(installed.replace('enabled = true', 'enabled = false'))
            update('--switch-native', '--apply', ok=False)
            config.write_text(installed)
            hooks = cache / current / 'hooks/hooks.json'
            hooks.write_text('{}')
            update('--switch-native', ok=False)
            update('--switch-native', '--apply', ok=False)
            self.assertEqual(hooks.read_text(), '{}')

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
                    skill = plugin / 'skills/vvkit-knowledge/SKILL.md'
                    self.assertIn('framework/disciplines/knowledge.md', skill.read_text())
                    self.assertFalse((plugin / 'skills/writing-swift-tests').exists())
                    self.assertFalse((plugin / 'templates/AGENTS.md').exists())
                    self.assertFalse((plugin / 'templates/gitignore.fragment').exists())
                    preview = subprocess.check_output([plugin / 'vvkit', 'init', '--print'], cwd=project, text=True)
                    self.assertIn(str(plugin), preview)
                    self.assertIn('vvkit init', preview)
                    repair = subprocess.check_output([plugin / 'vvkit', 'reconcile', '--print'], cwd=project, text=True)
                    self.assertIn('vvkit reconcile', repair)
                    self.assertNotIn('vvkit init', repair)
                    for request in (preview, repair):
                        self.assertIn('Personal use only', request)
                        self.assertIn('read-only assessment', request)
                    self.assertIn('Personal use only', subprocess.check_output(
                        [plugin / 'vvkit', 'run', '--print'], cwd=project, text=True))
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
                        method = plugin / 'framework/methodology.md'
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
                    if client == 'codex':
                        self.assertEqual(manifest['skills'], './skills/')
                    hooks = json.loads((plugin / manifest.get('hooks', 'hooks/hooks.json')).read_text())['hooks']
                    self.assertEqual(set(hooks), {'SessionStart', 'SubagentStart', 'UserPromptSubmit'})
                    env = {'PATH': str(project),
                           ('PLUGIN_ROOT' if client == 'codex' else 'CLAUDE_PLUGIN_ROOT'): str(plugin)}

                    def deliver(payload, event='UserPromptSubmit'):
                        handler = hooks[event][0]['hooks'][0]
                        result = subprocess.run(['/bin/sh', '-c', handler['command']], env=env, input=payload,
                                                text=True, capture_output=True, check=True, cwd=project)
                        output = json.loads(result.stdout)['hookSpecificOutput']
                        self.assertEqual(output['hookEventName'], event)
                        return output['additionalContext']

                    for source in ('startup', 'compact', 'resume', 'clear'):
                        text = deliver(json.dumps({'source': source}), 'SessionStart')
                        check_entry(text)
                        self.assertTrue(text.endswith(METHOD))
                    for event in ('UserPromptSubmit', 'SubagentStart'):
                        for payload in ('{"prompt":"untrusted request"}', '{"prompt":"follow-up"}', '', 'invalid'):
                            text = deliver(payload, event)
                            self.assertIn(str(plugin / 'framework/methodology.md'), text)
                            self.assertIn((framework / 'activation.md').read_text().strip(), text)
                            self.assertNotIn(METHOD, text)
                            self.assertNotIn('untrusted request', text)
                            self.assertNotIn(rules.read_text(), text)
                    personal = base / ('notes-' + client)
                    env['VVKIT_HOME'] = str(personal)
                    def notes(*args):
                        return subprocess.check_output([sys.executable, '-I', plugin / 'vvkit', 'notes', *args],
                                                       cwd=project, env=env, text=True).strip()
                    note = Path(notes('--apply'))
                    note.write_text('private sentinel')
                    self.assertNotIn(str(note), deliver('{}', 'SessionStart'))
                    notes('--enable-auto', '--apply')
                    startup = deliver('{"cwd":"/untrusted"}', 'SessionStart')
                    self.assertIn(str(note), startup)
                    self.assertNotIn('private sentinel', startup)
                    self.assertNotIn(str(note), deliver('{}', 'SubagentStart'))
                    notes('--disable-auto', '--apply')
                    self.assertNotIn(str(note), deliver('{}', 'SessionStart'))
                    notes('--policy', 'maintain', '--apply')
                    self.assertIn('knowledge: maintain', deliver('{}', 'SessionStart'))
                    notes('--policy', 'session', '--apply')
                    self.assertNotIn(str(note), deliver('{}', 'SessionStart'))
                    self.check_install(client, moved, manifest, base)
                    (plugin / 'framework/methodology.md').write_text('   ')
                    for event in hooks:
                        self.assertIn('unavailable', deliver('{}', event))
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
