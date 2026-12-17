import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from runtime.vvkit import checks


class UnittestRunner(unittest.TestCase):
    def test_total_or_malformed_ids_cannot_prove_rule_coverage(self):
        links = [dict(id="SAVE", version=1, tests=["save"])]
        counts = dict(status="verified", passed=2)
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / "vvkit-passed.json"
            for value in (None, '["save"]', '["save","save"]', '["save",null]', "bad"):
                if value is not None:
                    path.write_text(value)
                result = checks.match_tests(path, counts, links)
                self.assertEqual((result["status"], result["reason"]), ("unverified", "test-ids"))

    def test_receipt_counts_only_completed_successes(self):
        runner = Path(__file__).resolve().parents[2] / "scripts/test-unittest.py"
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            tests, logs = root / "tests", root / "logs"
            tests.mkdir()
            for body, passed, code in [("pass", 1, 0), ("self.skipTest('not available')", 0, 1),
                                       ("self.fail()", 0, 1)]:
                (tests / "test_sample.py").write_text(
                    "import unittest\nclass Case(unittest.TestCase):\n"
                    "    @unittest.skip('skip')\n    def test_ignored(self): pass\n"
                    f"    def test_sample(self): {body}\n")
                result = subprocess.run([sys.executable, "-B", str(runner), "-s", "tests"],
                                        cwd=root, env=dict(os.environ, KIT_TEST_LOG_DIR=str(logs)),
                                        capture_output=True)
                self.assertEqual(result.returncode, code, result.stderr)
                receipt = json.loads((logs / "vvkit-result.json").read_text())
                self.assertEqual((receipt["passed"], receipt["exit"]), (passed, code))
