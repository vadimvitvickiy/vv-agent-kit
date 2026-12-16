import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from runtime.vvkit import profiles, review

MODEL = "deepseek/deepseek-flash"
RESULT = {"line": 5, "date": "2026-01-12"}


class DirectTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "db.sqlite"
        self.db = review.connect(self.path)
        self.addCleanup(self.db.close)
        self.run_id = review.start(self.db, "weekly", "deepseek")
        env = patch.dict(os.environ, DEEPSEEK_API_KEY="test-key-only")
        env.start()
        self.addCleanup(env.stop)
        transport = patch("runtime.vvkit.deepseek.HTTPSConnection")
        self.connect = transport.start()
        self.addCleanup(transport.stop)
        self.conn = self.connect.return_value
        self.response = self.conn.getresponse.return_value
        self.response.status = 200

    def reply(self, content, **fields):
        message = dict(role="assistant", content=content, **fields)
        self.response.read.return_value = json.dumps({
            "model": "deepseek-flash",
            "choices": [dict(finish_reason="stop", message=message)]
        }).encode()

    def test_exact_authorization_and_no_key_in_state(self):
        self.assertRaises(ValueError, review.dispatch, self.db, self.run_id, "openai/other")
        self.connect.assert_not_called()
        prompt = review.preview(self.db, self.run_id)["prompt"]
        self.reply(json.dumps(RESULT))
        review.dispatch(self.db, self.run_id, MODEL)
        self.connect.assert_called_once_with("api.deepseek.com", timeout=90)
        args, kwargs = self.conn.request.call_args
        self.assertEqual(args, ("POST", "/chat/completions"))
        self.assertEqual(kwargs["headers"]["Authorization"], "Bearer test-key-only")
        body = json.loads(kwargs["body"])
        self.assertEqual(body["model"], "deepseek-flash")
        self.assertEqual(body["messages"], [{"role": "user", "content": prompt}])
        self.assertNotIn("tools", body)
        self.assertEqual(review.coordinate(self.db, self.run_id)["next"], "complete")
        self.assertNotIn(b"test-key-only", self.path.read_bytes())
        self.conn.close.assert_called_once()

    def test_missing_key_leaves_run_ready(self):
        del os.environ["DEEPSEEK_API_KEY"]
        self.assertRaisesRegex(ValueError, "DEEPSEEK_API_KEY", review.dispatch,
                               self.db, self.run_id, MODEL)
        self.assertEqual(review.status(self.db, self.run_id)["status"], "ready")
        self.connect.assert_not_called()

    def test_rate_limit_has_no_fallback(self):
        self.response.status = 429
        self.response.getheader.return_value = "12"
        self.assertRaises(profiles.RateLimited, review.dispatch, self.db, self.run_id, MODEL)
        result = review.coordinate(self.db, self.run_id)
        self.assertEqual(result["retry_after_ms"], 12000)
        self.assertEqual(result["next"], "stop")
        self.conn.request.assert_called_once()

    def test_refuse_redirect_wrong_model_tools_and_duplicates(self):
        for kind in ("redirect", "wrong", "tool", "duplicate", "oversize"):
            with self.subTest(kind=kind):
                run = review.start(self.db, "weekly", "deepseek")
                self.response.status = 302 if kind == "redirect" else 200
                self.reply(json.dumps(RESULT))
                if kind == "wrong":
                    self.response.read.return_value = self.response.read.return_value.replace(
                        b"deepseek-flash", b"another")
                if kind == "tool":
                    self.reply(json.dumps(RESULT), tool_calls=[{}])
                if kind == "duplicate":
                    self.reply('{"line":1,"line":5,"date":"2026-01-12"}')
                if kind == "oversize":
                    self.response.read.return_value = b" " * 2000000
                self.assertRaises((ValueError, RuntimeError), review.dispatch, self.db, run, MODEL)
                self.assertEqual(review.status(self.db, run)["status"], "unverified")

    def test_reject_profile_with_alternate_destination(self):
        for model in ["openai/other", "deepseek/other"]:
            with self.assertRaises(ValueError):
                profiles.parse(json.dumps({"other": {"runtime":"deepseek","model":model}}))
