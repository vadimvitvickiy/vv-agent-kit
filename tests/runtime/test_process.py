import os
import sys
import tempfile
import time
import unittest
from pathlib import Path

from runtime.vvkit import process


class WorkerProcess(unittest.TestCase):
    def invoke(self, source, timeout=5):
        with tempfile.TemporaryDirectory() as cwd:
            return process.run([sys.executable, "-B", "-c", source], cwd=cwd,
                               prompt="question", env={"PATH": os.defpath}, timeout=timeout)

    def test_exact_limit_and_no_stderr_in_reply(self):
        result = self.invoke(f"""
import sys
assert sys.stdin.read() == 'question'
sys.stderr.write('e' * 2000000)
sys.stdout.write('a' * {process.LIMIT})
""")
        self.assertEqual(len(result), process.LIMIT)
        self.assertEqual(set(result), {"a"})

    def test_stop_at_first_excess_byte_without_waiting_for_eof(self):
        with self.assertRaisesRegex(RuntimeError, "limit"):
            self.invoke(f"""
import sys, time
sys.stdout.buffer.write(b'x' * {process.LIMIT + 1})
sys.stdout.flush()
time.sleep(30)
""")

    @unittest.skipUnless(os.name == "posix", "requires process groups")
    def test_timeout_stops_descendant_holding_stdout_after_parent_exit(self):
        with tempfile.TemporaryDirectory() as tmp:
            marker = Path(tmp) / "alive"
            script = f"import time; time.sleep(1.6); open({str(marker)!r}, 'w').close()"
            with self.assertRaises(TimeoutError):
                self.invoke(f"""
import subprocess, sys
subprocess.Popen([sys.executable, '-c', {script!r}])
""", timeout=1)
            time.sleep(1)
            self.assertFalse(marker.exists())

    def test_invalid_utf8_nonzero_exit_and_timeout(self):
        for code, error in [("import sys; sys.stdout.buffer.write(bytes([255]))", ValueError),
                            ("print('{}'); raise SystemExit(2)", RuntimeError),
                            ("import time; time.sleep(20)", TimeoutError)]:
            with self.subTest(code=code), self.assertRaises(error):
                self.invoke(code, timeout=1)
