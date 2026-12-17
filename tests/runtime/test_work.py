import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from runtime.vvkit import profiles, review, tasks, work


class Work(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.doc = self.root / "input"
        self.doc.write_text("Preserve drafts")
        self.state = self.root / "db"
        db = review.connect(self.state)
        self.db = db
        self.addCleanup(db.close)
        project = tasks.save_project(db, "Inbox", self.doc)
        self.run_id = tasks.start(db, project["project"], "Save", self.doc)["run"]
        for stage in ("design", "plan"):
            tasks.record(db, self.run_id, stage, self.doc)
        self.steps = [
            dict(id="store", role="developer", objective="Persist the draft"),
            dict(id="ui", role="integrator", objective="Connect editor", after=["store"],
                 profile="codex", guidance="structured"),
        ]

    def cli(self, command, *args, error=False):
        result = subprocess.run([sys.executable, "-B", "-m", "runtime.vvkit",
                                 "--state", self.state, command, self.run_id, *args],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 2 if error else 0, result.stderr)
        if not error:
            return json.loads(result.stdout)

    def schedule(self, steps, error=False):
        self.doc.write_text(json.dumps(steps))
        return self.cli("task-schedule", "--file", self.doc, error=error)

    def test_dependency_requires_accepted_report_across_processes(self):
        self.assertEqual(self.schedule(self.steps)["ready"], ["store"])
        self.cli("task-claim", "ui", "--worker", "local", error=True)
        claim = self.cli("task-claim", "store", "--worker", "one")
        attempt = claim["attempt"]
        self.assertIn("planning-changes", claim["contract"]["skills"])
        with patch("runtime.vvkit.guides.roles", return_value={}):
            work.schedule(self.db, self.run_id, self.doc, profiles.BUILTINS)
            replay = work.brief(self.db, self.run_id, attempt)
            self.assertEqual(replay["contract"], claim["contract"])
            self.assertEqual(replay["input_sha256"], claim["input_sha256"])
        self.cli("task-claim", "store", "--worker", "two", error=True)
        self.assertEqual(self.cli("resume")["next"], "reconcile")
        self.assertEqual(self.schedule(self.steps)["ready"], [])
        self.doc.write_text("Added SQLite")
        self.cli("task-submit", attempt, "--digest", "wrong", "--file", self.doc, error=True)
        self.cli("task-submit", attempt, "--digest", claim["input_sha256"], "--file", self.doc)
        self.assertEqual(self.cli("coordinate")["next"], "inspect")
        self.cli("task-claim", "ui", "--worker", "local", error=True)
        digest = self.cli("task-brief", attempt)["digest"]
        self.cli("task-accept", attempt, "--digest", "wrong", error=True)
        self.cli("task-accept", attempt, "--digest", digest)
        brief = self.cli("task-claim", "ui", "--worker", "two")
        self.assertNotIn("contract", brief)
        self.assertEqual(brief["inputs"], {"store": "Added SQLite"})
        self.assertEqual(brief["profile"], "codex")
        self.assertEqual(brief["requested"]["runtime"], "codex")
        self.assertEqual(brief["boundary"], "local-only")
        self.assertEqual(brief["context"], "Preserve drafts")
        self.assertNotEqual(brief["input_sha256"], claim["input_sha256"])
        self.assertEqual(brief["guidance"], "structured")
        self.assertEqual(brief["criteria"], "Preserve drafts")
        self.cli("task-submit", brief["attempt"], "--digest", brief["input_sha256"], "--file", self.doc)
        self.cli("task-accept", brief["attempt"], "--digest", digest)
        self.assertEqual(self.cli("resume")["next"], "local-start")

    def test_legacy_schedule_replays_without_new_contract_or_hint_changes(self):
        step = dict(self.steps[0], guidance="structured")
        stored = dict(step, after=[], profile="local", coding_rules="original")
        with self.db:
            self.db.execute("INSERT INTO schedules VALUES (?, ?)", (self.run_id, json.dumps([stored])))
        self.schedule([step])
        claim = self.cli("task-claim", "store", "--worker", "local")
        self.assertNotIn("contract", claim)
        self.assertIn("implement the smallest", claim["hints"][-1])
        self.assertEqual(claim["coding_rules"], "original")

    def test_structured_review_has_no_implementation_instruction(self):
        self.schedule([dict(id="inspect", role="reviewer", objective="Check drafts",
                            guidance="structured")])
        brief = self.cli("task-claim", "inspect", "--worker", "local")
        self.assertIn("read-only", brief["contract"]["boundary"])
        self.assertNotIn("implement", " ".join(brief["hints"]))

    def test_schedule_preserves_original_coding_rules(self):
        self.schedule(self.steps)
        claim = self.cli("task-claim", "store", "--worker", "local")
        for rule in ("decomposition", "modularisation", "SOLID", "DRY", "YAGNI"):
            self.assertIn(rule, claim["coding_rules"])
        with patch.object(work, "CODING_RULES", "changed guidance"):
            work.schedule(self.db, self.run_id, self.doc, review.BUILTINS)
            self.assertEqual(work.brief(self.db, self.run_id, claim["attempt"]), claim)

    def test_trace_correlates_attempts_without_report_or_return_text(self):
        self.schedule(self.steps)
        claim = self.cli("task-claim", "store", "--worker", "local")
        old = claim["attempt"]
        self.doc.write_text("private failure data")
        self.cli("task-return", old, "--file", self.doc)
        fresh = self.cli("task-claim", "store", "--worker", "local")
        trace = self.cli("troubleshoot")
        self.assertNotIn("private", json.dumps(trace))
        self.assertNotIn("Preserve drafts", json.dumps(trace))
        self.assertEqual(trace["investigation"]["action"], "reconcile")
        self.assertEqual(trace["investigation"]["attempt"], fresh["attempt"])
        self.run_id = old
        previous = self.cli("troubleshoot")
        self.assertEqual(previous["investigation"]["action"], "reproduce")
        self.assertEqual(previous["investigation"]["evidence"], trace["events"][-2]["seq"])
        self.assertEqual([e["event"] for e in previous["events"][-3:]],
                         ["assignment.claimed", "assignment.returned", "assignment.claimed"])
        self.assertEqual(previous["events"][-1]["step"], "store")
        self.assertFalse(trace["partial"])

    def test_invalid_graph_and_schedule_replacement_are_rejected(self):
        first, last = self.steps
        for bad in ([], [first, first], [last], [dict(first, after=["ui"]), last],
                    [dict(first, command="delete")], [dict(first, after=[{}])],
                    [dict(first, profile="missing")], [dict(first, profile="offline")]):
            self.schedule(bad, error=True)
        self.schedule(self.steps)
        self.schedule([first], error=True)
        self.assertEqual(self.cli("resume")["ready"], ["store"])

    def test_role_map_pins_settings_and_rejects_ambiguous_routes(self):
        roles = self.root / "roles.json"
        args = ("task-schedule", "--file", self.doc, "--roles", roles)
        config = dict(developer=dict(profile="local", guidance="structured",
                                     guide="verifying-changes"),
                      integrator=dict(profile="codex"))
        roles.write_text(json.dumps(config))
        self.doc.write_text(json.dumps(self.steps))
        self.cli(*args, error=True)
        self.doc.write_text(json.dumps([self.steps[0], dict(id="ui", role="integrator",
                                                           objective="Connect editor")]))
        for bad in ({"developer": config["developer"]},
                    dict(config, developer=dict(profile="local", guide="unknown")),
                    dict(config, developer=dict(profile="local", command="run"))):
            roles.write_text(json.dumps(bad))
            self.cli(*args, error=True)
        roles.write_text(json.dumps(config))
        scheduled = self.cli(*args)
        self.assertEqual(scheduled["steps"][1]["requested"]["runtime"], "codex")
        config["developer"]["profile"] = "codex"
        roles.write_text(json.dumps(config))
        self.cli(*args, error=True)
        roles.unlink()
        brief = self.cli("task-claim", "store", "--worker", "inline")
        self.assertEqual(brief["profile"], "local")
        self.assertEqual(brief["guidance"], "structured")
        self.assertEqual(brief["guide"], "verifying-changes")
        document = self.cli("task-guide", brief["attempt"])
        self.assertEqual(document["sha256"], brief["guide_sha256"])
        self.assertEqual(document["name"], brief["guide"])
        with patch("runtime.vvkit.guides.read", return_value={"sha256": "changed"}):
            with self.assertRaisesRegex(ValueError, "guide changed"):
                work.guide(self.db, self.run_id, brief["attempt"])

    def test_return_preserves_history_and_late_reply_cannot_replace_new_work(self):
        self.schedule(self.steps)
        claim = self.cli("task-claim", "store", "--worker", "local")
        old = claim["attempt"]
        self.doc.write_text("Stopped before editing, proceed locally")
        self.cli("task-return", old, "--file", self.doc)
        new = self.cli("task-claim", "store", "--worker", "local")
        self.assertNotEqual(old, new["attempt"])
        self.assertEqual(new["previous"], {"attempt": old, "reason": self.doc.read_text()})
        self.cli("task-submit", old, "--digest", claim["input_sha256"], "--file", self.doc, error=True)
        self.assertEqual(self.cli("task-brief", old)["state"], "returned")
        self.assertEqual(self.cli("task-brief", new["attempt"]), new)

    def test_independent_step_waits_for_reconciliation_and_inspection(self):
        self.schedule([self.steps[0], dict(self.steps[1], after=[])])
        claim = self.cli("task-claim", "store", "--worker", "one")
        attempt = claim["attempt"]
        self.assertEqual(self.cli("resume")["next"], "reconcile")
        self.cli("task-claim", "ui", "--worker", "two", error=True)
        self.doc.write_text("Partial change")
        self.cli("task-submit", attempt, "--digest", claim["input_sha256"], "--file", self.doc)
        self.cli("task-claim", "ui", "--worker", "two", error=True)
        self.cli("task-return", attempt, "--file", self.doc, error=True)
        digest = self.cli("task-brief", attempt)["digest"]
        self.doc.write_text("Missing tests")
        self.cli("task-return", attempt, "--digest", digest, "--file", self.doc)
        resumed = self.cli("resume")
        self.assertEqual(resumed["ready"], ["store", "ui"])
        self.assertEqual(resumed["steps"][0]["returned"], [attempt])
        self.assertEqual(self.cli("task-brief", attempt)["report"], "Partial change")
