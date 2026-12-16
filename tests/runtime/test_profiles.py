import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from runtime.vvkit import review
from runtime.vvkit.profiles import parse


class Profiles(unittest.TestCase):
    def test_inventory_reports_missing_dependencies_without_launch(self):
        with patch.dict(os.environ, {}, clear=True), patch("shutil.which", return_value=None), \
                patch.object(review.harness, "executable", side_effect=ValueError()), \
                patch("subprocess.Popen", side_effect=AssertionError):
            profiles = review.routes()["profiles"]
        for name, dependency in (("codex", "codex"), ("hybrid", "opencode"),
                                 ("deepseek", "DEEPSEEK_API_KEY"), ("harness", "dsh")):
            self.assertEqual(profiles[name]["missing_local"], [dependency])
            self.assertEqual(profiles[name]["dispatch_flags"], ["--allow-model"])
        self.assertEqual(profiles["offline"]["dispatch_flags"], [])
        self.assertEqual(profiles["offline"]["guidance"], "native")

    def test_cli_inventory_merges_custom_routes_without_state_or_credentials(self):
        with tempfile.TemporaryDirectory() as tmp:
            state = Path(tmp) / "state"
            config = Path(tmp) / "profiles.json"
            config.write_text('{"lab":{"runtime":"external","model":"lab/small","guidance":"guided"}}')
            output = subprocess.check_output(
                [sys.executable, "-B", "-m", "runtime.vvkit", "--state", state,
                 "--profiles", config, "routes"],
                env=dict(os.environ, DEEPSEEK_API_KEY="private-test-token"))
            self.assertFalse(state.exists())
        self.assertNotIn(b"private-test-token", output)
        inventory = json.loads(output)
        self.assertEqual(inventory["scope"], "synthetic-review")
        profiles = inventory["profiles"]
        self.assertEqual(profiles["deepseek"]["missing_local"], [])
        self.assertEqual(profiles["lab"]["guidance"], "guided")
        self.assertEqual(profiles["lab"]["dispatch_flags"], ["--allow-model", "--worker"])

    def test_model_is_selected_by_profile(self):
        profile = parse('{"lab": {"runtime":"opencode","model":"example/reviewer"}}')
        self.assertEqual(profile["lab"]["model"], "example/reviewer")

    def test_invalid_routes(self):
        for data in ['{"lab":{"runtime":"codex","model":"other/test"}}',
                     '{"lab":{"runtime":"codex","model":"openai/--flag"}}',
                     '{"x":{"runtime":"opencode"}}',
                     '{"x":{"runtime":"opencode","model":"no-provider"}}',
                     '{"x":{"runtime":"opencode","model":"p/m","allow":"shell"}}',
                     '{"x":{"runtime":"shell","model":"p/m"}}',
                     '{"x":{},"x":{"runtime":"opencode","model":"p/m"}}',
                     '{"offline":{"runtime":"opencode","model":"p/m"}}']:
            with self.subTest(data=data), self.assertRaises(ValueError):
                parse(data)
