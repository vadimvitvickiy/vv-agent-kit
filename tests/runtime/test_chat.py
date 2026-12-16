import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from runtime.vvkit import host, process, profiles, review

MODEL = "gateway.example/vendor/worker:small"
RESULT = {"line": 5, "date": "2026-01-12"}


def routes(model):
    return profiles.parse(json.dumps({"lab": {"runtime": "chat", "model": model,
                                               "guidance": "structured"}}))


class ChatTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "state"
        self.db = review.connect(self.path)
        self.addCleanup(self.db.close)
        env = patch.dict(os.environ, VVKIT_CHAT_ORIGIN="https://gateway.example",
                         VVKIT_CHAT_API_KEY="test-secret", DEEPSEEK_API_KEY="unrelated")
        env.start()
        self.addCleanup(env.stop)

    def test_native_worker_does_not_inherit_http_provider_keys(self):
        source = ("import os; print(sorted(k for k in os.environ "
                  "if k in ('VVKIT_CHAT_API_KEY', 'DEEPSEEK_API_KEY')))")
        result = process.run([sys.executable, "-I", "-c", source], cwd=self.path.parent,
                             prompt="", timeout=5)
        self.assertEqual(result.strip(), "[]")

    def test_exact_model_and_trusted_host_are_both_required_before_claim(self):
        config = routes(MODEL)
        run = review.start(self.db, "weekly", "lab", config)
        with patch("runtime.vvkit.chat.HTTPSConnection") as connect:
            self.assertRaises(ValueError, review.dispatch, self.db, run, "gateway.example/other", config)
            for origin in ("", "http://gateway.example", "https://gateway.example.evil",
                           "https://user@gateway.example", "https://gateway.example/?token=key"):
                with self.subTest(origin=origin), patch.dict(os.environ, VVKIT_CHAT_ORIGIN=origin):
                    self.assertRaises(ValueError, review.dispatch, self.db, run, MODEL, config)
                    self.assertTrue(host.routes(config)["profiles"]["lab"]["missing_local"])
                    self.assertEqual(review.status(self.db, run)["status"], "ready")
            connect.assert_not_called()

    def test_adapter_keeps_nested_model_and_original_prompt(self):
        config = routes(MODEL)
        run = review.start(self.db, "weekly", "lab", config)
        prompt = review.preview(self.db, run, config)["prompt"]
        with patch("runtime.vvkit.chat.HTTPSConnection") as connect:
            conn = connect.return_value
            response = conn.getresponse.return_value
            response.status = 200
            message = dict(role="assistant", content=json.dumps(RESULT))
            response.read.return_value = json.dumps(dict(model="vendor/worker:small",
                choices=[dict(message=message, finish_reason="stop")])).encode()
            review.dispatch(self.db, run, MODEL, config)
            connect.assert_called_once_with("gateway.example", timeout=90)
            args, kwargs = conn.request.call_args
            self.assertEqual(args, ("POST", "/v1/chat/completions"))
            self.assertEqual(kwargs["headers"]["Authorization"], "Bearer test-secret")
            self.assertEqual(json.loads(kwargs["body"]), dict(model="vendor/worker:small",
                             messages=[dict(role="user", content=prompt)], stream=False))
        self.assertEqual(review.coordinate(self.db, run, config)["next"], "complete")
        self.assertNotIn(b"test-secret", self.path.read_bytes())

    def test_loopback_requires_explicit_port_and_no_credentials(self):
        model = "127.0.0.1:8080/local-model"
        config = routes(model)
        run = review.start(self.db, "weekly", "lab", config)
        with patch.dict(os.environ, VVKIT_CHAT_ORIGIN="http://127.0.0.1:8080"), \
                patch("runtime.vvkit.chat.HTTPConnection") as connect:
            self.assertRaises(ValueError, review.dispatch, self.db, run, model, config)
            connect.assert_not_called()
            del os.environ["VVKIT_CHAT_API_KEY"]
            conn = connect.return_value
            conn.getresponse.return_value.status = 302
            self.assertRaises(RuntimeError, review.dispatch, self.db, run, model, config)
            self.assertNotIn("Authorization", conn.request.call_args.kwargs["headers"])
            conn.request.assert_called_once()
            self.assertEqual(review.coordinate(self.db, run, config)["next"], "stop")

    def test_profiles_cannot_supply_endpoint_credentials_or_ambiguous_origins(self):
        for model in ("localhost:0/m", "user@host/m", "host:65536/m", "host/path?token=x",
                      "gateway.example/../model", "https://host/m", "gateway.example/"):
            with self.subTest(model=model):
                self.assertRaises(ValueError, routes, model)
        self.assertRaises(ValueError, profiles.parse, json.dumps({"lab": dict(
            runtime="chat", model=MODEL, endpoint="https://other.example")}))
