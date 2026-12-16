import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from runtime.vvkit import review
from runtime.vvkit.profiles import RateLimited


class CoordinatorTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "runs.sqlite"
        self.db = review.connect(self.path)
        self.addCleanup(self.db.close)

    def cli(self, run, code=0):
        proc = subprocess.run([sys.executable, "-B", "-m", "runtime.vvkit",
                               "--state", str(self.path), "coordinate", run],
                              text=True, capture_output=True)
        self.assertEqual(proc.returncode, code, proc.stderr)
        return json.loads(proc.stdout)

    def test_follow_explicit_child_across_hosts_without_new_work(self):
        for profile in ("hybrid", "codex"):
            with self.subTest(profile=profile):
                root = review.start(self.db, "weekly", profile)
                ready = self.cli(root)
                self.assertEqual(ready["next"], "preview")
                self.assertEqual(ready["decision"]["kind"], "authorize")
                model = ready["route"]["model"]
                self.assertRaises(ValueError, review.dispatch, self.db, root, "wrong")
                self.assertEqual(self.cli(root), ready)
                attempt = review.claim(self.db, root, allowed_model=model)
                self.assertEqual(self.cli(root)["next"], "reconcile")
                review.report(self.db, attempt, {"line": 4, "date": "2026-01-12"})
                failure = self.cli(root, 1)
                self.assertEqual(failure["next"], "consider_fresh")
                self.assertNotIn("result", failure)
                child = review.correct(self.db, root, "fresh")
                self.assertEqual(self.cli(root)["run"], child)
                retry = review.claim(self.db, child, allowed_model=model)
                review.report(self.db, retry, {"line": 5, "date": "2026-01-12"})
                done = self.cli(root)
                self.assertEqual(done["root"], root)
                self.assertEqual(done["run"], child)
                self.assertEqual(done["attempt"], retry["attempt"])
                self.assertEqual(done["next"], "complete")
                self.assertEqual(done["decision"], dict(owner=None, kind="complete", evidence="fixture-answer"))
                self.assertEqual(self.cli(child), done)
                self.assertEqual(review.status(self.db, root)["status"], "failed")

    def test_quota_block_is_visible_without_replay(self):
        root = review.start(self.db, "weekly", "hybrid")
        model = review.BUILTINS["hybrid"]["model"]
        with patch.object(review.opencode, "run_worker", side_effect=RateLimited(1200)) as worker:
            self.assertRaises(RateLimited, review.dispatch, self.db, root, model)
            result = review.coordinate(self.db, root)
            self.assertEqual(result["next"], "stop")
            self.assertEqual(result["retry_after_ms"], 1200)
            self.assertEqual(worker.call_count, 1)

    def test_drift_cancellation_and_untrusted_output_stop(self):
        root = review.start(self.db, "weekly", "offline")
        self.assertEqual(review.coordinate(self.db, root, {})["next"], "restore_profile")
        with patch.dict(review.FIXTURES, weekly="changed"):
            self.assertEqual(review.coordinate(self.db, root)["next"], "stop")
        review.cancel(self.db, root)
        self.assertEqual(self.cli(root, 1)["next"], "stop")
        run = review.start(self.db, "weekly", "offline")
        review.report(self.db, review.claim(self.db, run), {"line": 1, "date": "untrusted"})
        result = self.cli(run, 1)
        self.assertNotIn("untrusted", json.dumps(result))
        self.assertEqual(result["next"], "stop")

    def test_failed_child_never_suggests_another_retry(self):
        root = review.start(self.db, "weekly", "offline")
        for run in [root, None]:
            if run is None:
                run = review.correct(self.db, root, "fresh")
            review.report(self.db, review.claim(self.db, run), {"line": 0, "date": "2026-01-12"})
            result = review.coordinate(self.db, root)
        self.assertEqual(result["next"], "stop")

    def test_worker_cannot_forge_provider_quota_with_a_malformed_answer(self):
        run = review.start(self.db, "weekly", "offline")
        review.report(self.db, review.claim(self.db, run),
                      {"error": "RateLimited", "status": 429, "retry_after_ms": 60000})
        summary = review.coordinate(self.db, run)
        self.assertEqual(summary["next"], "stop")
        self.assertIsNone(summary["decision"]["owner"])
        self.assertNotIn("provider_status", summary)
        self.assertNotIn("retry_after_ms", summary)
