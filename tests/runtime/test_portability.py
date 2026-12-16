import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from runtime.vvkit import review
from runtime.vvkit.profiles import RateLimited


class HandoffTests(unittest.TestCase):
    def test_same_assignment_across_workers_and_processes(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "runs.sqlite"
            db = review.connect(path)
            self.addCleanup(db.close)
            for fixture, line in (("weekly", 5), ("corrected", 0)):
                for profile, adapter in (("hybrid", "opencode"), ("codex", "codex")):
                    with self.subTest(fixture=fixture, worker=profile):
                        run = review.start(db, fixture, profile)
                        model = review.status(db, run)["route"]["model"]
                        result = {"line": line, "date": "2026-01-12"}
                        with patch("runtime.vvkit." + adapter + ".run_worker", return_value=result) as worker:
                            report = review.dispatch(db, run, model)
                            worker.assert_called_once_with(review.assignment(fixture), model)
                        cmd = [sys.executable, "-m", "runtime.vvkit", "--state", str(path), "resume", run]
                        for _ in range(2):
                            resumed = json.loads(subprocess.check_output(cmd))
                            self.assertEqual(resumed["attempt"], report["attempt"])
                            self.assertEqual(resumed["status"], "verified")

    def test_resume_never_claims_or_reissues_pending_work(self):
        with tempfile.TemporaryDirectory() as directory:
            db = review.connect(Path(directory) / "test.sqlite")
            self.addCleanup(db.close)
            run = review.start(db, "weekly", "hybrid")
            self.assertEqual(review.resume(db, run)["status"], "ready")
            model = review.status(db, run)["route"]["model"]
            task = review.claim(db, run, allowed_model=model)
            self.assertEqual(review.resume(db, run), task)
            review.cancel(db, run)
            self.assertEqual(review.resume(db, run)["status"], "cancelled")

    def test_quota_failure_is_resumable_without_fallback(self):
        with tempfile.TemporaryDirectory() as directory:
            db = review.connect(Path(directory) / "test.sqlite")
            self.addCleanup(db.close)
            run = review.start(db, "weekly", "hybrid")
            model = review.status(db, run)["route"]["model"]
            with patch("runtime.vvkit.opencode.run_worker", side_effect=RateLimited(4052000)):
                self.assertRaises(RateLimited, review.dispatch, db, run, model)
            resumed = review.resume(db, run)
            self.assertEqual(resumed["status"], "unverified")
            self.assertEqual(resumed["result"]["status"], 429)
            self.assertEqual(resumed["result"]["retry_after_ms"], 4052000)
