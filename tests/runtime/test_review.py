import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from runtime.vvkit import review


class ReviewTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "state.sqlite"
        self.db = review.connect(self.path)
        self.addCleanup(self.db.close)
        self.run = review.start(self.db, "weekly", "offline")

    def test_resume_in_another_process(self):
        review.dispatch(self.db, self.run)
        command = [sys.executable, "-m", "runtime.vvkit", "--state", str(self.path),
                   "verify", self.run]
        result = subprocess.run(command, capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(result.stdout)["status"], "verified")
        self.assertRaises(ValueError, review.dispatch, self.db, self.run)

    def test_corrected_example(self):
        run = review.start(self.db, "corrected", "offline")
        review.dispatch(self.db, run)
        self.assertEqual(review.verify(self.db, run)["status"], "verified")

    def test_wrong_line_wrong_date_and_missing_evidence(self):
        for reply, verdict in [
            ({"line": 6, "date": "2026-01-12"}, "failed"),
            ({"line": 5, "date": "2026-01-06"}, "failed"),
            ({"date": "2026-01-12"}, "unverified"),
        ]:
            with self.subTest(reply=reply):
                run = review.start(self.db, "weekly", "offline")
                task = review.claim(self.db, run)
                review.report(self.db, task, reply)
                self.assertEqual(review.verify(self.db, run)["status"], verdict)

    def test_no_duplicate_dispatch_or_late_report(self):
        task = review.claim(self.db, self.run)
        self.assertRaises(ValueError, review.claim, self.db, self.run)
        review.cancel(self.db, self.run)
        self.assertRaises(ValueError, review.report, self.db, task, {})
        self.assertEqual(review.status(self.db, self.run)["status"], "cancelled")

    def test_mismatched_or_replayed_result(self):
        task = review.claim(self.db, self.run)
        for field in ("attempt", "digest", "run"):
            self.assertRaises(ValueError, review.report, self.db, dict(task, **{field: "other"}), {})
        review.report(self.db, task, {})
        self.assertRaises(ValueError, review.report, self.db, task, {})

    def test_new_input_invalidates_evidence(self):
        review.dispatch(self.db, self.run)
        review.verify(self.db, self.run)
        with patch.dict(review.FIXTURES, weekly="changed"):
            self.assertEqual(review.status(self.db, self.run)["status"], "stale")

    def test_no_implicit_external_route(self):
        self.assertRaises(ValueError, review.start, self.db, "weekly", "unknown")
        run = review.start(self.db, "weekly", "hybrid")
        self.assertRaises(ValueError, review.dispatch, self.db, run)
        self.assertEqual(review.status(self.db, run)["status"], "ready")

    def test_profile_change_does_not_redirect_a_run(self):
        routes = {"lab": {"runtime": "opencode", "model": "p/first"}}
        run = review.start(self.db, "weekly", "lab", routes)
        routes["lab"]["model"] = "p/second"
        self.assertRaises(ValueError, review.dispatch, self.db, run, "p/second", routes)

    def test_worker_error_survives_restart_without_retry(self):
        run = review.start(self.db, "weekly", "hybrid")
        model = review.status(self.db, run)["route"]["model"]
        with patch("runtime.vvkit.opencode.run_worker", side_effect=TimeoutError):
            self.assertRaises(TimeoutError, review.dispatch, self.db, run, model)
        task = review.status(self.db, run)
        self.assertEqual(task["status"], "unverified")
        self.assertEqual(task["result"], {"error": "TimeoutError"})
        self.assertRaises(ValueError, review.dispatch, self.db, run, model)
