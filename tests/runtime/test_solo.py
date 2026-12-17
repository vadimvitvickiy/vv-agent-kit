import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest

from runtime.vvkit import review, tasks


class Solo(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)
        self.git("init", "-q")
        self.source = self.repo / "store.py"
        self.source.write_text("before")
        self.git("add", "store.py")
        self.git("commit", "-qm", "base")
        self.source.write_text("after")
        self.git("add", "store.py")
        self.state = self.repo / ".git" / "state"
        self.db = review.connect(self.state)
        self.addCleanup(self.db.close)
        self.doc = self.state.with_name("criteria")
        self.doc.write_text("Keep saved drafts")
        project = tasks.save_project(self.db, "Inbox", self.doc)
        self.start = ["task-start", "--objective", "Save", "--criteria", self.doc,
                      "--project", project["project"]]
        self.schedule = self.state.with_name("schedule")
        self.schedule.write_text('[{"id":"save","role":"developer","objective":"Save"}]')
        self.assessment = self.state.with_name("architecture")
        self.assessment.write_text(json.dumps(dict(choice="extend", boundary="Store",
            rationale="Existing owner", regression=self.doc.read_text(), observability="Trace saves")))

    def git(self, *args):
        subprocess.run(["git", "-c", "core.fsmonitor=false", "-c", "user.name=Test",
                        "-c", "user.email=t@example.org", "-c", "commit.gpgsign=false",
                        *args], cwd=self.repo, check=True)

    def cli(self, *args, data="", code=0):
        proc = subprocess.run([sys.executable, "-B", "-m", "runtime.vvkit", "--state", self.state,
                               *args], input=data, text=True, capture_output=True)
        self.assertEqual(proc.returncode, code, proc.stderr)
        return json.loads(proc.stdout) if code != 2 else proc.stderr

    def plan(self, run):
        for stage in ("design", "plan"):
            result = self.cli("task-record", run, "--stage", stage, "--file", self.doc)
        return result

    def approve(self, review_id):
        current = self.cli("resume", review_id)
        report = json.dumps(dict(attempt=current["attempt"], digest=current["digest"],
                                 reviewed=current["paths"], findings=[]))
        self.cli("local-submit", review_id, data=report)
        return self.cli("local-decide", review_id, "--verdict", "approve", data=report)

    def verify(self, review_id):
        script = ("import os,json,time,pathlib; "
                  "p=pathlib.Path(os.environ['KIT_TEST_LOG_DIR'])/'vvkit-result.json'; "
                  "p.write_text(json.dumps(dict(passed=1,failed=0,exit=0,started=int(time.time()))))")
        return self.cli("local-test", review_id, "--", sys.executable, "-c", script)

    def test_review_contract_is_independent_of_execution(self):
        responsibilities = []
        for mode, owner in (("solo", "self"), ("collaborative", "reviewer")):
            run = self.cli(*self.start, "--mode", mode)["run"]
            self.cli("task-assess", run, "--file", self.assessment)
            self.plan(run)
            rid = self.cli("local-start", "--task", run, "--repo", self.repo,
                           "--staged", "--criteria", self.doc)["run"]
            brief = self.cli("local-brief", rid)
            self.assertEqual(brief["decision"]["owner"], owner)
            responsibilities.append([brief[key] for key in ("role", "objective", "contract")])
        self.assertEqual(*responsibilities)

    def test_solo_survives_restart_and_requires_fresh_verification(self):
        task = self.cli(*self.start, "--mode", "solo")
        run = task["run"]
        self.assertEqual(task["next"], "assess")
        policy = dict(mode="solo", model="inherit", guidance="minimal", delegation="disabled", review="self")
        self.assertEqual(task["execution"], policy)
        self.cli("task-record", run, "--stage", "design", "--file", self.doc, code=2)
        self.cli("task-assess", run, "--file", self.assessment)
        self.assertEqual(self.plan(run)["guide"], "planning-changes")
        self.cli("task-schedule", run, "--file", self.schedule, code=2)
        self.cli("task-claim", run, "save", "--worker", "local", code=2)
        self.cli("dispatch", run, "--allow-model", "offline", code=2)
        with self.db, self.assertRaisesRegex(sqlite3.IntegrityError, "solo"):
            self.db.execute("INSERT INTO schedules VALUES (?,?)", (run, "[]"))
        rid = self.cli("local-start", "--task", run, "--repo", self.repo,
                       "--staged", "--criteria", self.doc)["run"]
        brief = self.cli("local-brief", rid)
        self.assertEqual((brief["role"], brief["guidance"]), ("reviewer", "minimal"))
        self.assertEqual(brief["decision"]["owner"], "self")
        self.assertEqual(brief["execution"], policy)
        self.cli("local-brief", rid, "--guidance", "native", code=2)
        self.assertEqual(self.cli("coordinate", run)["guide"], "reflecting-on-changes")
        self.assertEqual(self.approve(rid)["next"], "test")
        self.assertEqual(self.cli("resume", run)["next"], "test")
        self.verify(rid)
        result = self.cli("resume", run)
        self.assertEqual((result["execution"], result["status"]), (policy, "verified"))
        events = [event["event"] for event in self.cli("trace", run)["events"]]
        self.assertIn("mode.solo", events)
        self.assertFalse(any(e.startswith("assignment.") for e in events))
        self.doc.write_text("Changed requirement")
        self.assertEqual(self.cli("resume", run, code=1)["status"], "stale")

    def test_refactor_requires_verified_base_without_worker(self):
        task = self.cli(*self.start, "--mode", "solo", "--guidance", "structured")
        run = task["run"]
        self.assertEqual(task["execution"]["guidance"], "structured")
        assessment = json.loads(self.assessment.read_text())
        tasks.assess(self.db, run, dict(assessment, choice="refactor-first"))
        self.assertEqual(self.plan(run)["next"], "verify-refactor")
        self.git("commit", "-qm", "extract")
        start = ["local-start", "--repo", self.repo, "--base", "HEAD^", "--criteria", self.doc]
        self.cli(*start, "--task", run, code=2)
        rid = self.cli(*start)["run"]
        self.approve(rid)
        bind = ["task-refactor", run, "--review", rid]
        self.cli(*bind, code=2)
        self.verify(rid)
        self.assertEqual(self.cli(*bind)["next"], "implement")
        self.assertEqual(self.cli(*bind)["refactor"]["review"], rid)

    def test_mode_is_independent_of_guidance_and_preserves_legacy(self):
        self.cli(*self.start, "--guidance", "guided", code=2)
        self.assertNotIn("execution", self.cli(*self.start))
        for mode, action in [("collaborative", "implement"), ("orchestrated", "schedule")]:
            task = self.cli(*self.start, "--mode", mode, "--guidance", "minimal")
            run = task["run"]
            self.assertEqual(self.plan(run)["next"], action)
            if mode == "orchestrated":
                self.cli("local-start", "--task", run, "--repo", self.repo,
                         "--staged", "--criteria", self.doc, code=2)
            self.cli("task-schedule", run, "--file", self.schedule)
            claim = self.cli("task-claim", run, "save", "--worker", "local")
            self.assertEqual(claim["execution"], task["execution"])
            self.assertEqual(claim["guidance"], "minimal")
