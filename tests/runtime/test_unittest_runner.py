import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class UnittestRunner(unittest.TestCase):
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
