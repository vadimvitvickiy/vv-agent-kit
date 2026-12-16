import json
import os
from pathlib import Path
import subprocess
import tempfile
import time
import unittest
import uuid

ROOT = Path(__file__).resolve().parents[2]


class TestGate(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)
        self.logs = self.repo / ".agents/state/test-runs"
        self.logs.mkdir(parents=True)
        self.env = dict(os.environ, TMPDIR=tmp.name, KIT_TEST_COMMAND="test",
                        KIT_TEST_LOG_DIR=str(self.logs), KIT_SOURCE_GLOB="*.py")
        self.git("init", "-q")
        self.git("config", "core.fsmonitor", "false")
        self.git("-c", "user.name=Fixture", "-c", "user.email=test@example.invalid",
                 "-c", "commit.gpgsign=false", "commit", "--allow-empty", "-qm", "base")
        self.source = self.repo / "module.py"
        self.source.write_text("pass")
        self.now = int(time.time())
        os.utime(self.source, (self.now - 10,) * 2)

    def git(self, *args):
        subprocess.run(["git", "-c", "core.fsmonitor=false", *args], cwd=self.repo, check=True)

    def gate(self):
        payload = json.dumps({"session_id": uuid.uuid4().hex, "cwd": str(self.repo)})
        return subprocess.run(["bash", str(ROOT / "hooks/test-gate.sh")], env=self.env,
                              input=payload, text=True, capture_output=True).returncode

    def test_only_current_nonempty_success_suppresses_reminder(self):
        (self.logs / "build.log").write_text("build OK")
        self.assertEqual(self.gate(), 2)
        evidence = self.logs / "vvkit-result.json"
        good = dict(started=self.now, passed=3, failed=0, exit=0)
        for change in (dict(passed=0), dict(exit=1), dict(failed=1), dict(passed="3"),
                       dict(started=self.now-20), dict(started=self.now+100)):
            with self.subTest(change=change):
                evidence.write_text(json.dumps(dict(good, **change)))
                self.assertEqual(self.gate(), 2)
        evidence.write_text(json.dumps(good))
        self.assertEqual(self.gate(), 0)
        evidence.write_text("incomplete")
        self.assertEqual(self.gate(), 2)

    def test_go_runner_invalidates_previous_success(self):
        scripts = self.repo / "scripts"
        scripts.mkdir()
        runner = scripts / "test.sh"
        runner.write_bytes((ROOT / "plugins/go/templates/scripts/test.sh").read_bytes())
        go = scripts / "go"
        for result in ("pass", "skip", "fail"):
            go.write_text('#!/bin/sh\necho \'{"Action":"' + result + '","Test":"TestA"}\'\n'
                          + ("exit 1\n" if result == "fail" else ""))
            go.chmod(0o755)
            env = dict(self.env, PATH=str(scripts) + os.pathsep + os.environ["PATH"],
                       KIT_LOG_ROOT=str(self.logs.parent))
            run = subprocess.run(["bash", str(runner)], env=env, capture_output=True)
            self.assertEqual(run.returncode, 0 if result == "pass" else 1, run.stderr)
            self.assertEqual(self.gate(), 0 if result == "pass" else 2)
