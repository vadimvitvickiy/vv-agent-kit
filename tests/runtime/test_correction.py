import json
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

from runtime.vvkit import review


class CorrectionTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "reviews.sqlite"
        self.db = review.connect(self.path)
        self.addCleanup(self.db.close)

    def rejected(self, line=4, day="2026-01-12", profile="offline"):
        run = review.start(self.db, "weekly", profile)
        model = review.status(self.db, run)["route"]["model"]
        attempt = review.claim(self.db, run, allowed_model=model)
        review.report(self.db, attempt, {"line": line, "date": day})
        review.verify(self.db, run)
        return run

    def test_cli_retry_is_explicit_and_resumable(self):
        parent = self.rejected()
        snapshot = review.status(self.db, parent)
        command = [sys.executable, "-m", "runtime.vvkit", "--state", str(self.path),
                   "correct", parent, "--strategy", "fresh"]
        child = json.loads(subprocess.check_output(command))
        self.assertEqual((child["parent"], child["status"]), (parent, "ready"))
        self.assertNotEqual(child["digest"], snapshot["digest"])
        self.assertEqual(review.resume(self.db, child["run"]), child)
        review.dispatch(self.db, child["run"])
        self.assertEqual(review.resume(self.db, child["run"])["status"], "verified")
        self.assertEqual(review.correct(self.db, parent, "fresh"), child["run"])
        self.assertEqual(review.status(self.db, parent), snapshot)

    def test_no_chain_or_cancel_replay(self):
        parent = self.rejected()
        child = review.correct(self.db, parent, "fresh")
        attempt = review.claim(self.db, child)
        review.report(self.db, attempt, {"line": 2, "date": "2026-01-12"})
        review.verify(self.db, child)
        self.assertRaises(ValueError, review.correct, self.db, child, "fresh")
        other = self.rejected()
        cancelled = review.correct(self.db, other, "fresh")
        late = review.claim(self.db, cancelled)
        review.cancel(self.db, cancelled)
        self.assertRaises(ValueError, review.report, self.db, late, {})
        self.assertEqual(review.correct(self.db, other, "fresh"), cancelled)

    def test_only_current_well_formed_failures(self):
        ready = review.start(self.db, "weekly", "offline")
        for run in (ready, self.rejected(8), self.rejected(-1), self.rejected(day="x"),
                    self.rejected(day="2026-02-31"), self.rejected(5), self.rejected(True)):
            self.assertRaises(ValueError, review.correct, self.db, run, "fresh")
        review.cancel(self.db, ready)
        self.assertRaises(ValueError, review.correct, self.db, ready, "fresh")
        parent = self.rejected()
        self.assertRaises(ValueError, review.correct, self.db, parent, "evidence")
        with patch.dict(review.FIXTURES, weekly="changed"):
            self.assertRaises(ValueError, review.correct, self.db, parent, "fresh")

    def test_route_requires_new_authorization_and_same_prompt(self):
        parent = self.rejected(profile="codex")
        self.assertRaises(ValueError, review.correct, self.db, parent, "fresh",
                          {"codex": review.BUILTINS["hybrid"]})
        child = review.correct(self.db, parent, "fresh")
        preview = review.preview(self.db, child)
        with patch.object(review.codex, "run_worker", return_value={}) as worker:
            self.assertRaises(ValueError, review.dispatch, self.db, child)
            worker.assert_not_called()
            model = preview["route"]["model"]
            review.dispatch(self.db, child, model)
            worker.assert_called_once_with(preview["prompt"], model)

    def test_changed_evidence_or_missing_link_invalidates_child(self):
        for sql in ("UPDATE reviews SET result='{}' WHERE run=?",
                    "UPDATE reviews SET attempt='other' WHERE run=?",
                    "DELETE FROM corrections WHERE parent=?"):
            parent = self.rejected()
            child = review.correct(self.db, parent, "fresh")
            with self.db:
                self.db.execute(sql, (parent,))
            self.assertEqual(review.status(self.db, child)["status"], "stale")
            self.assertRaises(ValueError, review.dispatch, self.db, child)

    def test_concurrent_requests_and_rollback(self):
        parent = self.rejected()
        self.db.execute("""CREATE TEMP TRIGGER abort_link BEFORE INSERT ON corrections
                           BEGIN SELECT RAISE(ABORT,'abort'); END""")
        self.assertRaises(sqlite3.IntegrityError, review.correct, self.db, parent, "fresh")
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM reviews").fetchone()[0], 1)

        def create(_):
            with closing(review.connect(self.path)) as db:
                return review.correct(db, parent, "fresh")

        with ThreadPoolExecutor(2) as pool:
            self.assertEqual(len(set(pool.map(create, range(2)))), 1)
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM reviews").fetchone()[0], 2)
