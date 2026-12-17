import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from runtime.vvkit import delivery, loop, review


class RepairLoop(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.state = Path(tmp.name) / "db"
        self.db = review.connect(self.state)
        self.addCleanup(self.db.close)
        loop.install(self.db)

    def test_interruption_at_every_handoff_has_one_committed_effect(self):
        run = loop.start(self.db, 7)["run"]
        roles = ["verify", "investigate", "instrument", "verify", "investigate", "repair", "verify"]
        for index, role in enumerate(roles):
            with patch.object(loop, "handoff", side_effect=InterruptedError):
                with self.assertRaises(InterruptedError):
                    loop.advance(self.db, run)
            self.assertEqual(len(loop.status(self.db, run)["steps"]), index)
            result = subprocess.check_output([sys.executable, "-B", "-m", "runtime.vvkit",
                                              "--state", self.state, "loop-run", run, "--once"])
            state = json.loads(result)
            self.assertEqual(len(state["steps"]), index+1)
            self.assertEqual(state["steps"][-1]["role"], role)
        self.assertEqual(state["next"], "complete")
        self.assertEqual(loop.advance(self.db, run), state)
        self.assertNotIn("private fixture", json.dumps(state))
        self.assertEqual(state["steps"][4]["reason"], "duplicate_after_ack_loss")
        evidence = state["steps"][-1]["evidence"]
        self.assertTrue(delivery.verify(evidence))
        evidence["events"][0]["payload"] = "private fixture"
        self.assertFalse(delivery.verify(evidence))
        del evidence["events"][0]["payload"]
        evidence["events"][0]["trace_id"] = "unrelated"
        self.assertFalse(delivery.verify(evidence))

    def test_budget_and_no_progress_escalate(self):
        run = loop.start(self.db, 3)["run"]
        stopped = loop.advance(self.db, run)
        self.assertEqual(stopped["next"], "escalate")
        self.assertEqual(stopped["steps"][-1]["reason"], "budget")
        run = loop.start(self.db, 10)["run"]
        with patch.object(delivery, "diagnosis", return_value="missing_trace"):
            result = loop.advance(self.db, run)
        self.assertEqual(result["next"], "escalate")
        self.assertEqual(result["steps"][-1]["reason"], "no_progress")

    def test_only_local_verification_accepts_a_worker_proposal(self):
        for answer, outcome in [({"key":"operation_id"}, "complete"), ({"key":"payload"}, "escalate"),
                                ({"key":"operation_id", "extra":"private"}, "escalate")]:
            run = loop.start(self.db, 8)["run"]
            with patch.object(loop.host, "check_route"), patch.object(
                    loop.host, "invoke", return_value=answer) as worker:
                state = loop.advance(self.db, run, allow_model=loop.profiles.DIRECT_MODEL)
                self.assertEqual(state["next"], outcome)
                worker.assert_called_once_with(dict(runtime="deepseek", model=loop.profiles.DIRECT_MODEL),
                                               loop.PROMPT, None)
                self.assertNotIn("private", json.dumps(state))
                self.assertEqual(loop.advance(self.db, run), state)

    def test_uncertain_dispatch_never_repeats_or_falls_back(self):
        run = loop.start(self.db, 8)["run"]
        with patch.object(loop.host, "check_route"), patch.object(
                loop.host, "invoke", side_effect=TimeoutError) as worker:
            with self.assertRaisesRegex(RuntimeError, "reconcile"):
                loop.advance(self.db, run, allow_model=loop.profiles.HARNESS_MODEL)
            for model in (None, loop.profiles.HARNESS_MODEL, loop.profiles.DIRECT_MODEL):
                result = loop.advance(self.db, run, allow_model=model)
                self.assertEqual(result["next"], "reconcile")
            worker.assert_called_once()

    def test_stale_evidence_cannot_drive_repair(self):
        run = loop.start(self.db, 8)["run"]
        state = loop.advance(self.db, run, once=True)
        receipt = state["steps"][0]
        receipt["evidence"]["committed"] = ["a","b"]
        with self.db:
            self.db.execute("UPDATE loop_steps SET receipt=?", (json.dumps(receipt),))
        with self.assertRaisesRegex(ValueError, "stale"):
            loop.advance(self.db, run)
