import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

from runtime.vvkit import profiles, review


class GuidanceTests(unittest.TestCase):
    def test_each_profile_changes_the_brief_but_keeps_the_answer_key(self):
        with tempfile.TemporaryDirectory() as d, closing(review.connect(Path(d)/"state")) as db:
            briefs = set()
            for level in ("native", "minimal", "guided", "structured"):
                routes = profiles.parse('{"lab":{"runtime":"codex","model":"openai/test",'
                                        '"guidance":"' + level + '"}}')
                run = review.start(db, "weekly", "lab", routes)
                preview = review.preview(db, run, routes)
                self.assertEqual(preview["status"], "ready")
                self.assertIsNone(preview["attempt"])
                with patch("runtime.vvkit.codex.run_worker",
                           return_value={"line": 4, "date": "2026-01-12"}) as worker:
                    review.dispatch(db, run, "openai/test", routes)
                    prompt = worker.call_args.args[0]
                self.assertEqual(preview["prompt"], prompt)
                self.assertIn(review.assignment("weekly"), prompt)
                self.assertNotIn("2026-01-12", prompt)
                briefs.add(prompt)
                self.assertEqual(review.resume(db, run)["status"], "failed")
            self.assertEqual(len(briefs), 4)

    def test_bad_or_changed_guidance_cannot_dispatch(self):
        with self.assertRaises(ValueError):
            profiles.parse('{"lab":{"runtime":"codex","model":"openai/test","guidance":"auto"}}')
        with tempfile.TemporaryDirectory() as d, closing(review.connect(Path(d)/"state")) as db:
            routes = profiles.parse('{"lab":{"runtime":"codex","model":"openai/test","guidance":"guided"}}')
            run = review.start(db, "weekly", "lab", routes)
            routes["lab"]["guidance"] = "structured"
            self.assertRaises(ValueError, review.claim, db, run, routes, "openai/test")
            self.assertEqual(review.status(db, run)["status"], "ready")
