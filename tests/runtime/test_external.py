import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from runtime.vvkit import profiles, review

MODEL = "local/team/model:small"


class ExternalTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.state = self.root / "state"
        self.db = review.connect(self.state)
        self.addCleanup(self.db.close)
        self.config = self.root / "profiles.json"
        self.config.write_text(json.dumps({"lab": {"runtime":"external", "model":MODEL,
                                                   "guidance":"structured"}}))
        self.routes = profiles.parse(self.config.read_text())
        self.run_id = review.start(self.db, "weekly", "lab", self.routes)
        self.worker = self.root / "worker with spaces"

    def test_real_process_round_trip_and_host_isolation(self):
        self.worker.write_text(f"#!{sys.executable}\n" + """
import json, os, sys
request = json.load(sys.stdin)
assert request["schema"] == 1 and request["role"] == "reviewer"
assert request["model"] == "local/team/model:small"
assert "Locate the start date" in request["prompt"]
assert not os.listdir(".") and "SECRET_CANARY" not in os.environ
print(json.dumps({"schema":1,"model":request["model"],
                  "result":{"line":5,"date":"2026-01-12"}}))
""")
        self.worker.chmod(0o700)
        cmd = [sys.executable, "-B", "-m", "runtime.vvkit", "--profiles", str(self.config),
               "--state", str(self.state), "dispatch", self.run_id, "--worker", str(self.worker),
               "--allow-model", MODEL]
        with patch.dict(os.environ, SECRET_CANARY="should not cross"):
            subprocess.check_output(cmd)
        self.assertEqual(review.coordinate(self.db, self.run_id)["next"], "complete")

    def test_profile_cannot_grant_execution(self):
        for path, model in [(None, MODEL), ("relative", MODEL), (str(self.worker), MODEL),
                            (sys.executable, "other/model")]:
            with self.assertRaises(ValueError):
                review.dispatch(self.db, self.run_id, model, self.routes, worker_path=path)
            self.assertEqual(review.status(self.db, self.run_id)["status"], "ready")
        self.assertRaises(ValueError, profiles.parse,
                          '{"lab":{"runtime":"external","model":"a/b","worker":"/bin/sh"}}')

    def test_invalid_reply_cannot_verify(self):
        for output in ['{}', '{"schema":1,"model":"other","result":{}}',
                       '{"schema":1,"schema":1,"model":"local/team/model:small","result":{}}',
                       '{"schema":1,"model":"local/team/model:small","result":{},"tool":"x"}']:
            run = review.start(self.db, "weekly", "lab", self.routes)
            with patch.object(subprocess, "run", return_value=subprocess.CompletedProcess(
                    [], 0, output)):
                self.assertRaises((ValueError, RuntimeError), review.dispatch,
                                  self.db, run, MODEL, self.routes, worker_path=sys.executable)
            self.assertEqual(review.status(self.db, run)["status"], "unverified")
