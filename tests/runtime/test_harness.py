import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from runtime.vvkit import harness, review


def events(*middle, reason="completed", session="one"):
    rows = [{"type": "session", "sessionId": "one"}, *middle,
            {"type": "final", "sessionId": session, "reason": {"kind": reason},
             "text": '{"line":5,"date":"2026-01-12"}'}]
    return "\n".join(map(json.dumps, rows))


class HarnessTests(unittest.TestCase):
    def test_isolated_account_worker(self):
        def execute(cmd, **opts):
            overlay = Path(cmd[cmd.index("--patch") + 1])
            self.assertEqual(overlay.parent, Path(opts["cwd"]))
            self.assertEqual(cmd[cmd.index("--permission-mode")+1], "read-only")
            self.assertEqual(cmd[cmd.index("--approval-policy")+1], "never")
            self.assertNotIn("DEEPSEEK_API_KEY", opts["env"])
            self.assertNotIn("--session-id", cmd)
            self.assertEqual(opts["input"], review.assignment("weekly"))
            config = overlay.read_text()
            self.assertIn("provider: deepseek-account", config)
            self.assertIn("model: deepseek-flash", config)
            for name in ("tool-bash", "tool-web", "tool-fs", "tool-subagent",
                         "llm-deepseek", "llm-retry", "agent-instructions"):
                self.assertIn(f"id: {name}\n  disabled: true", config)
            return subprocess.CompletedProcess(cmd, 0, events({"type":"thinking","text":"ignored"}))

        with tempfile.TemporaryDirectory() as tmp:
            db = review.connect(Path(tmp) / "db.sqlite")
            self.addCleanup(db.close)
            run = review.start(db, "weekly", "harness")
            with patch.object(harness, "executable", return_value="/test/dsh"), \
                    patch.object(subprocess, "run", side_effect=execute) as worker:
                self.assertRaises(ValueError, review.dispatch, db, run, "deepseek/deepseek-flash")
                review.dispatch(db, run, "deepseek-account/deepseek-flash")
                self.assertEqual(worker.call_count, 1)
            self.assertEqual(review.coordinate(db, run)["next"], "complete")
            self.assertNotIn("ignored", str(review.status(db, run)))

    def test_reject_tool_partial_or_foreign_session(self):
        for output in (events({"type":"tool_call"}), events(reason="failed"),
                       events(session="two"), events()+"\n{}", "{}", "[]"):
            with self.subTest(output=output), self.assertRaises(RuntimeError):
                harness.decode(output)

    def test_process_failure_never_accepted(self):
        with patch.object(harness, "executable", return_value="/test/dsh"):
            with patch.object(subprocess, "run", return_value=subprocess.CompletedProcess(
                    [], 1, events())):
                self.assertRaises(RuntimeError, harness.run_worker, "task",
                                  "deepseek-account/deepseek-flash")
