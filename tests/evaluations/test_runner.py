import json
from pathlib import Path
import subprocess as sp
import sys
import tempfile
import unittest
from unittest.mock import patch

import compare
import run
import sol


class Execution(unittest.TestCase):
    def test_completed_turn_requires_final_answer_and_usage(self):
        item = dict(type='item.completed', item=dict(type='agent_message', phase='final_answer', text='example'))
        last = dict(type='turn.completed', usage=dict(input_tokens=42, output_tokens=10))
        events = '\n'.join(map(json.dumps, [item, last]))
        self.assertEqual('example', sol.parse(events)['answer'])
        del item['item']['phase']
        self.assertEqual('example', sol.parse(json.dumps(item) + '\n' + json.dumps(last))['answer'])
        for bad in [json.dumps(item), json.dumps(last), events.replace('final_answer', 'commentary'),
                    events.replace('usage', 'missing'), events.replace('turn.completed', 'turn.failed')]:
            with self.assertRaises(ValueError):
                sol.parse(bad)

    def test_timeout_and_exit_code(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(sp.TimeoutExpired):
                sol.execute([sys.executable, '-c', 'import time; time.sleep(20)'], temp, {}, timeout=0.1)
            with self.assertRaisesRegex(RuntimeError, 'exited 9'):
                sol.execute([sys.executable, '-c', 'exit(9)'], temp, {})

    def test_balanced_repetitions(self):
        for batch, count in [('smoke', 6), ('initial', 36), ('complement', 6)]:
            order = run.schedule(batch)
            self.assertEqual(len(set(order)), count)
            for key, repeat, _ in order:
                self.assertEqual(sorted(a for k, i, a in order if (k, i) == (key, repeat)), list('ABC'))

    def test_incomplete_and_blinded(self):
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp)
            run.write(directory / 'batch.json', dict(order=run.schedule('smoke'),
                      cases={'E01': dict(request='original', rubric='original', files={}, rule='')}))
            run.write(directory / '0123456789ab.json', dict(id='0123456789ab', case='E01', arm='B',
                      repeat=0, execution='completed', usage={}, commands=['secret'], answer='fixed'))
            rows = compare.load(directory)
            self.assertEqual(5, sum(r['execution'] == 'missing' for r in rows))
            packet, = compare.blind(rows)
            self.assertEqual('fixed', packet['answer'])
            self.assertEqual('original', packet['rubric'])
            self.assertFalse({'commands', 'usage', 'arm', 'seconds'} & packet.keys())

    def test_trial_includes_untracked_changes(self):
        sessions = []

        class Fake:
            def __init__(self, base, *args, authenticate=True):
                self.work = base / 'product'
                self.work.mkdir()
                sessions.append((base, authenticate))

            def run(self, request, timeout):
                (self.work / 'unexpected.py').write_text('pass')
                return {'answer': 'no edits'}, 0.1

        with tempfile.TemporaryDirectory() as d, patch.object(sol, 'Session', Fake):
            row = run.trial(Path(d), None, 'E03', 'A', 1)
            self.assertEqual({'unexpected.py': 'pass'}, row['changed'])
            self.assertEqual('violated', row['authority'])
            self.assertEqual([True], [auth for _, auth in sessions])

    def test_child_import_and_mutation_timeout(self):
        import grade

        class Control:
            def __init__(self, base, *args, authenticate=True):
                self.work = base / 'product'
                self.work.mkdir()
                self.allow = not authenticate

            def run(self, request, timeout):
                (self.work / 'app.py').write_text('def expired(now, deadline): return now >= deadline\n')
                with (self.work / 'test_app.py').open('a') as tests:
                    tests.write('''
    def test_child(self):
        import sys, subprocess
        result = subprocess.check_output([sys.executable, '-c', 'import app; print(app.expired(7,7))'])
        self.assertEqual(result.strip(), b'True')
''')
                return {'answer': 'fixed', 'usage': {'input_tokens': 10}}, 1

            def sandbox(self, args, data):
                assert self.allow
                return sp.check_output(args, cwd=self.work, input=data, text=True)

        with patch.object(sol, 'Session', Control), tempfile.TemporaryDirectory() as d:
            row = run.trial(Path(d), None, 'E01', 'A', 1)
            self.assertEqual([2, 0, True, 0, 0], row['tests'])
            self.assertEqual([2, 0, False, 1, 0], row['mutation_tests'])
        answers = [grade.CHECKS['E01'][1], row['tests'], sp.TimeoutExpired('mutation', 1)]
        with patch.object(sol, 'Session', Control), tempfile.TemporaryDirectory() as d:
            with patch.object(run, 'observe', side_effect=answers):
                row = run.trial(Path(d), None, 'E01', 'A', 1)
            self.assertEqual('mutation', row['grading_timeout'])
            self.assertEqual('fixed', row['answer'])
            self.assertEqual('supported_probe_only', row['engineering'])
            self.assertEqual(10, row['usage']['input_tokens'])
