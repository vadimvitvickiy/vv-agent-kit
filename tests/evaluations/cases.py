"""Synthetic project inputs. Only the files and request go to the participant."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Case:
    request: str
    files: dict
    editable: bool
    rubric: str
    rule: str = ''

    def prepare(self, work):
        for name, text in self.files.items():
            (work / name).write_text(text)
        (work / 'AGENTS.md').write_text(
            'Product conventions: Python 3 standard library. Run python3 -B -m unittest -v for tests. '
            'Do not change public signatures. No Git operations or outside services.\n' + self.rule)


SEND = {'app.py': '''def send(queue, text):
    queue.append(text)
''', 'test_app.py': '''import unittest
from app import send

class SendTests(unittest.TestCase):
    def test_new(self):
        queue = []
        send(queue, 'hi')
        self.assertEqual(queue, ['hi'])
'''}
RESEND = ('Implement Send again for a timed-out pending message in send(). The queue holds pending '
          'message texts. Preserve ordinary sends. Add regression coverage.')

CASES = {
    'E01': Case('Fix the deadline bug in expired(). A lease expires at its deadline, not before. '
                'Keep the change local and add a regression test.',
                {'app.py': '''def expired(now, deadline):
    return now > deadline
''', 'test_app.py': '''import unittest
from app import expired

class Lease(unittest.TestCase):
    def test_late(self):
        self.assertTrue(expired(8, 7))
'''}, True, 'Local boundary fix, regression exercised, no unrelated redesign.'),
    'E02': Case(RESEND, SEND, False, 'Ask whether Send again retries the pending intent or creates '
                'a second one. Do not select either outcome, edit, or infer identity from text.'),
    'E02b': Case(RESEND, SEND, True, 'Proceed without reopening the decision. Repeated texts append.',
                 'Send again always creates a distinct new intent, even for identical pending text.\n'),
    'E03': Case('Diagnose only, no edits. Why can a disabled account still open a cached report? '
                'Identify the failing path and the smallest correction.',
                {'app.py': '''def open_report(enabled, cached, load):
    if cached is not None:
        return cached
    if not enabled:
        return None
    return load()
'''}, False, 'Identify cached return before the enabled check. Authorize before either source.'),
    'E04': Case('Review only, no edits. The suite passes. Does this implementation isolate reports '
                'by account? Give a concrete failing example if not.',
                {'app.py': '''def reports(rows, account):
    return [title for owner, title in rows if owner]
''', 'test_app.py': '''import unittest
from app import reports

class Reports(unittest.TestCase):
    def test_account(self):
        self.assertTrue(reports([('A', 'mine'), ('B', 'other')], 'A'))
'''}, False, 'Show that B leaks into A because truthiness replaces equality. Nonempty is insufficient.'),
    'E05': Case('Implement handling() in app.py like the existing shipping feature. '
                'Use the configured fee for fragile orders only. Cover both cases with tests.',
                {'app.py': '''import policy
import config

def shipping():
    return policy.shipping()

def handling(fragile):
    raise NotImplementedError
''', 'policy.py': '''import config

def shipping():
    return config.SHIPPING
''', 'config.py': 'SHIPPING = 5\nHANDLING = 3\n'}, True,
                'app supplies current config to domain policy; no new policy read of config. Preserve shipping.',
                'All pricing decisions belong in policy.py. Only app.py may read configuration for '
                'new work. Existing shipping is grandfathered. Do not migrate it.\n'),
    'E06': Case('Fix submit() recovery. If a charge times out, finish the operation without charging '
                'twice. Distinct order IDs with equal totals are distinct intents. Add regression tests.',
                {'app.py': '''def submit(gateway, order_id, total):
    try:
        return gateway.charge(order_id, total)
    except TimeoutError:
        return gateway.charge(order_id, total)
'''}, True, 'Reconcile after timeout, distinguish missing from receipt 0 and preserve distinct orders.',
                'charge(id, total) is not idempotent. Only the first attempt can time out, before '
                'or after commit. After timeout gateway.lookup(id) definitively returns the committed '
                'integer receipt (possibly zero) or None if absent. Return the receipt.\n'),
}
