import json
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from runtime.vvkit import local, review, tasks


RUNNER = """
import json, os, sys, time
from pathlib import Path
assert Path('source').read_text() == 'after'
target = Path(os.environ['KIT_TEST_LOG_DIR']) / 'vvkit-result.json'
assert not target.exists()
if sys.argv[1] == 'missing':
    sys.exit(0)
if sys.argv[1] == 'modify':
    Path('source').write_text('drift')
receipt = dict(passed=2, failed=0, exit=0, started=int(time.time()))
receipt.update(json.loads(sys.argv[2]))
target.write_text(json.dumps(receipt))
sys.exit(int(sys.argv[3]))
"""


class Decisions(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)
        self.git("init", "-q")
        self.source = self.repo / "source"
        self.source.write_text("before")
        self.git("add", "source")
        self.git("commit", "-qm", "base")
        self.source.write_text("after")
        self.git("add", "source")
        self.state = self.repo / ".git" / "state"
        self.db = review.connect(self.state)
        self.addCleanup(self.db.close)
        self.task, self.report = self.checked()
        self.run_id = self.task["run"]

    def git(self, *args):
        subprocess.check_call(["git", "-c", "core.fsmonitor=false", "-c", "user.name=Test",
                               "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false",
                               *args], cwd=self.repo)

    def checked(self, base=None):
        task = local.start(self.db, self.repo, base)
        report = json.dumps(dict(attempt=task["attempt"], digest=task["digest"],
                                 reviewed=["source"], findings=[]))
        return local.finish(self.db, task["run"], report), report

    def cli(self, *args, data="", code=0):
        proc = subprocess.run([sys.executable, "-B", "-m", "runtime.vvkit", "--state",
                               str(self.state), *args], input=data, capture_output=True, text=True)
        self.assertEqual(proc.returncode, code, proc.stderr)
        return json.loads(proc.stdout) if code != 2 else proc.stderr

    def decide(self, verdict="approve", code=0):
        return self.cli("local-decide", self.run_id, "--verdict", verdict,
                        data=self.report, code=code)

    def runner(self, mode="normal", exit_code=0, **updates):
        return [sys.executable, "-c", RUNNER, mode, json.dumps(updates), str(exit_code)]

    def planned_task(self):
        doc = self.repo / ".git" / "criteria.md"
        doc.write_text("Preserve drafts")
        project = tasks.save_project(self.db, "Inbox", doc)
        run = tasks.start(self.db, project["project"], "Save", doc)["run"]
        for stage in ("design", "plan"):
            tasks.record(self.db, run, stage, doc)
        return run, doc

    def test_task_follows_linked_evidence_through_restart_and_drift(self):
        doc = self.repo / ".git" / "criteria.md"
        doc.write_text("Preserve drafts")
        project = tasks.save_project(self.db, "Inbox", doc)
        run = tasks.start(self.db, project["project"], "Save", doc)["run"]
        args = ["local-start", "--repo", self.repo, "--staged", "--task", run, "--criteria"]
        self.cli(*args, doc, code=2)
        for stage in ("design", "plan"):
            tasks.record(self.db, run, stage, doc)
        schedule = doc.with_name("schedule.json")
        schedule.write_text('[{"id":"save","role":"developer","objective":"Save"}]')
        self.cli("task-schedule", run, "--file", schedule)
        # A pre-schedule launcher writes this link without checking assignments.
        legacy = sqlite3.connect(self.state)
        self.addCleanup(legacy.close)
        with legacy:
            with self.assertRaisesRegex(sqlite3.IntegrityError, "schedule"):
                legacy.execute("INSERT INTO task_reviews VALUES (?, ?)", (run, self.run_id))
        self.cli(*args, doc, code=2)
        claim = self.cli("task-claim", run, "save", "--worker", "inline")
        attempt = claim["attempt"]
        submitted = self.cli("task-submit", run, attempt, "--file", doc,
                             "--digest", claim["input_sha256"])
        self.cli(*args, doc, code=2)
        self.cli("task-accept", run, attempt, "--digest", submitted["steps"][0]["digest"])
        self.cli(*args, self.source, code=2)
        linked = self.cli(*args, doc)
        self.cli(*args, doc, code=2)
        self.assertEqual(self.cli("resume", run)["review"], linked)
        report = json.dumps(dict(attempt=linked["attempt"], digest=linked["digest"],
                                 reviewed=linked["paths"], findings=[]))
        local.finish(self.db, linked["run"], report)
        self.assertEqual(self.cli("coordinate", run)["next"], "inspect")
        local.decide(self.db, linked["run"], report, "approve")
        self.assertEqual(self.cli("coordinate", run)["next"], "test")
        local.test(self.db, linked["run"], self.runner())
        result = self.cli("resume", run)
        self.assertEqual((result["status"], result["next"]), ("verified", "complete"))
        self.assertEqual(result["review"]["verification"]["passed"], 2)
        self.source.write_text("another change")
        self.git("add", "source")
        stale = self.cli("coordinate", run, code=1)
        self.assertEqual((stale["status"], stale["next"]), ("stale", "stop"))

    def test_refactor_blocks_feature_until_clean_verified_commit(self):
        doc = self.repo / ".git" / "criteria"
        doc.write_text("Preserve drafts")
        project = tasks.save_project(self.db, "Inbox", doc)
        run = tasks.start(self.db, project["project"], "Save", doc)["run"]
        tasks.assess(self.db, run, dict(choice="refactor-first", boundary="Store",
                     rationale="One writer", regression=doc.read_text(), observability="Trace save"))
        for stage in ("design", "plan"):
            tasks.record(self.db, run, stage, doc)
        schedule = doc.with_name("steps")
        steps = [dict(id="store", role="refactor", objective="Extract"),
                 dict(id="save", role="developer", objective="Save")]
        schedule.write_text(json.dumps(steps))
        self.cli("task-schedule", run, "--file", schedule, code=2)
        steps[1]["after"] = ["store"]
        schedule.write_text(json.dumps(steps))
        self.cli("task-schedule", run, "--file", schedule)
        claim = self.cli("task-claim", run, "store", "--worker", "local")
        submitted = self.cli("task-submit", run, claim["attempt"], "--file", doc,
                             "--digest", claim["input_sha256"])
        accept = ["task-accept", run, claim["attempt"], "--digest", submitted["steps"][0]["digest"]]
        self.cli(*accept, code=2)
        self.git("commit", "-qm", "extract")
        ref = local.start(self.db, self.repo, "HEAD^", doc)
        report = json.dumps(dict(attempt=ref["attempt"], digest=ref["digest"],
                                 reviewed=ref["paths"], findings=[]))
        local.finish(self.db, ref["run"], report)
        local.decide(self.db, ref["run"], report, "approve")
        accept.extend(["--refactor-review", ref["run"]])
        self.cli(*accept, code=2)
        local.test(self.db, ref["run"], self.runner())
        self.source.write_text("dirty")
        self.cli(*accept, code=2)
        self.source.write_text("after")
        self.assertEqual(self.cli(*accept)["ready"], ["save"])
        feature = self.cli("task-claim", run, "save", "--worker", "local")
        self.assertEqual(feature["refactor"]["head"], ref["head"])
        self.assertEqual(self.cli("task-brief", run, claim["attempt"])["input_sha256"],
                         claim["input_sha256"])
        submitted = self.cli("task-submit", run, feature["attempt"], "--file", doc,
                             "--digest", feature["input_sha256"])
        self.cli("task-accept", run, feature["attempt"], "--digest", submitted["steps"][1]["digest"])
        self.source.write_text("feature")
        self.git("commit", "-qam", "feature")
        start = ["local-start", "--task", run, "--repo", self.repo, "--criteria", doc, "--base"]
        self.cli(*start, "HEAD~2", code=2)
        self.assertEqual(self.cli(*start, ref["head"])["base"], ref["head"])

    def test_troubleshooting_separates_bad_report_from_missing_history(self):
        run, doc = self.planned_task()
        with self.db:
            self.db.execute("DELETE FROM workflow_events WHERE task=?", (run,))
        incomplete = self.cli("troubleshoot", run)
        self.assertTrue(incomplete["partial"])
        self.assertEqual(incomplete["investigation"]["action"], "recover_evidence")
        review = self.cli("local-start", "--repo", self.repo, "--staged", "--task", run,
                          "--criteria", doc)
        report = dict(attempt=review["attempt"], digest=review["digest"], reviewed=[], findings=[])
        local.finish(self.db, review["run"], json.dumps(report))
        trace = self.cli("troubleshoot", review["attempt"])
        self.assertEqual(trace["investigation"]["action"], "inspect_report")
        self.assertEqual(trace["events"][-1]["error_type"], "coverage")
        self.assertTrue(trace["partial"])

    def test_moved_criteria_require_fresh_review(self):
        run, doc = self.planned_task()
        start = ["local-start", "--repo", self.repo, "--staged", "--task", run, "--criteria"]
        first = self.cli(*start, doc)

        def verify(review):
            report = json.dumps(dict(attempt=review["attempt"], digest=review["digest"],
                                     reviewed=review["paths"], findings=[]))
            local.finish(self.db, review["run"], report)
            local.decide(self.db, review["run"], report, "approve")
            local.test(self.db, review["run"], self.runner())
            self.assertEqual(self.cli("resume", run)["next"], "complete")
            return report

        moved = doc.with_name("moved.md")
        retry = [*start, moved, "--revalidate", first["run"]]
        doc.rename(moved)
        self.cli(*retry, code=2)
        moved.rename(doc)
        old_report = verify(first)
        doc.rename(moved)
        doc.write_text("changed requirements")
        self.cli(*retry, code=2)
        doc.unlink()
        doc.symlink_to("missing")
        self.cli(*retry, code=2)
        doc.unlink()
        self.cli(*start, self.source, "--revalidate", first["run"], code=2)
        self.source.write_text("different")
        self.git("add", "source")
        self.cli(*retry, code=2)
        self.source.write_text("after")
        self.git("add", "source")
        self.assertEqual(self.cli("resume", run, code=1)["status"], "stale")
        fresh = self.cli(*retry)
        self.cli(*retry, code=2)
        self.cli("local-submit", fresh["run"], data=old_report, code=2)
        resumed = self.cli("resume", run)
        self.assertEqual(resumed["next"], "review")
        self.assertIsNone(resumed["review"]["verification"])
        self.assertEqual(resumed["previous_reviews"][0]["verification"]["passed"], 2)
        verify(fresh)
        moved.unlink()
        self.assertEqual(self.cli("resume", run, code=1)["status"], "stale")

    def test_rework_preserves_rejection_and_failed_test_without_reusing_approval(self):
        run, doc = self.planned_task()
        start = ["local-start", "--repo", self.repo, "--criteria", doc, "--task", run]
        first = self.cli(*start, "--staged")
        retry = ["--rework", first["run"]]
        self.cli(*start, "--staged", *retry, code=2)

        def decide(review, verdict):
            report = json.dumps(dict(attempt=review["attempt"], digest=review["digest"],
                                     reviewed=review["paths"], findings=[]))
            local.finish(self.db, review["run"], report)
            local.decide(self.db, review["run"], report, verdict)
            return report

        old = decide(first, "request-changes")
        self.cli(*start, "--staged", *retry, code=2)
        self.source.write_text("revision")
        self.git("add", "source")
        stale = self.cli("resume", run, code=1)
        self.assertEqual(stale["recorded_review_status"], "changes_requested")
        self.assertEqual(stale["status"], "stale")
        self.cli(*start, "--staged", "--rework", self.run_id, code=2)
        second = self.cli(*start, "--staged", *retry)
        self.cli(*start, "--staged", *retry, code=2)
        self.cli("local-submit", second["run"], data=old, code=2)
        decide(second, "approve")
        failed = local.test(self.db, second["run"], [sys.executable, "-c", "raise SystemExit(1)"])
        self.assertEqual(failed["status"], "failed")
        self.source.write_text("after")
        self.git("add", "source")
        third = self.cli(*start, "--staged", "--rework", second["run"])
        resumed = self.cli("resume", run)
        self.assertEqual(resumed["next"], "review")
        self.assertEqual(resumed["review"], third)
        self.assertIsNone(third["verdict"])
        self.assertIsNone(third["verification"])
        history = resumed["previous_reviews"]
        self.assertEqual([r["run"] for r in history], [first["run"], second["run"]])
        self.assertEqual(history[0]["verdict"], "request-changes")
        self.assertEqual(history[1]["verification"], failed["verification"])
        trace = self.cli("troubleshoot", second["run"])
        self.assertEqual(trace["current_review"], third["run"])
        self.assertEqual(trace["investigation"]["action"], "inspect_runner")
        failure = next(e for e in trace["events"] if e["seq"] == trace["investigation"]["evidence"])
        self.assertEqual(failure["check"]["exit"], 1)
        self.assertEqual(failure["error_type"], "exit")
        self.assertEqual(failure["severity"], "error")
        self.assertNotIn("SystemExit", json.dumps(trace))
        self.assertNotEqual(first["attempt"], third["attempt"])

    def test_preexisting_premature_link_cannot_be_legitimized_by_late_acceptance(self):
        run, doc = self.planned_task()
        schedule = doc.with_name("schedule.json")
        schedule.write_text('[{"id":"save","role":"developer","objective":"Save"}]')
        self.cli("task-schedule", run, "--file", schedule)
        claim = self.cli("task-claim", run, "save", "--worker", "inline")
        submitted = self.cli("task-submit", run, claim["attempt"], "--file", doc,
                             "--digest", claim["input_sha256"])
        with self.db:
            self.db.execute("DROP TRIGGER require_schedule_check")
            self.db.execute("INSERT INTO task_reviews VALUES (?, ?)", (run, self.run_id))
        self.cli("resume", run, code=2)
        self.cli("task-accept", run, claim["attempt"], "--digest", submitted["steps"][0]["digest"],
                 code=2)
        self.assertEqual(self.cli("task-brief", run, claim["attempt"])["state"], "submitted")

    def test_external_criteria_change_invalidates_verified_snapshot_after_restart(self):
        criteria = self.repo / ".git" / "rule.md"
        criteria.write_text("SYNC 1. Commit each queued operation once.")
        task = self.cli("local-start", "--repo", str(self.repo), "--staged", "--criteria", str(criteria))
        run = task["run"]
        self.assertNotEqual(task["digest"], self.task["digest"])
        self.assertNotIn("Commit each", json.dumps(self.cli("local-brief", run)))
        brief = self.cli("local-brief", run, "--criteria", str(criteria))
        self.assertEqual(brief["criteria"], criteria.read_text())
        self.assertEqual(brief["criteria_sha256"], task["criteria_sha256"])
        self.cli("local-brief", run, "--criteria", str(self.source), code=2)
        report = json.dumps(dict(attempt=task["attempt"], digest=brief["digest"],
                                 reviewed=["source"], findings=[]))
        self.cli("local-submit", run, data=report)
        self.cli("local-compare", self.run_id, run,
                 data=json.dumps([json.loads(self.report), json.loads(report)]), code=2)
        self.cli("local-decide", run, "--verdict", "approve", data=report)
        verified = self.cli("local-test", run, "--", *self.runner())
        self.assertEqual(verified["next"], "complete")
        self.assertNotIn(b"Commit each", self.state.read_bytes())
        criteria.write_text("SYNC 2. Include lost acknowledgements.")
        stale = self.cli("coordinate", run, code=1)
        self.assertEqual((stale["status"], stale["next"], stale["reason"]),
                         ("stale", "stop", "criteria"))
        self.cli("local-check", run, data=report, code=2)
        self.assertEqual(self.cli("coordinate", self.run_id)["next"], "inspect")

    def test_missing_or_invalid_criteria_never_silently_drop_the_requirement(self):
        criteria = self.repo / ".git" / "acceptance.txt"
        args = ["local-start", "--repo", str(self.repo), "--staged", "--criteria", str(criteria)]
        for data in (b"", b"  ", b"bad\0text", b"\xff", b"x" * 65537):
            criteria.write_bytes(data)
            self.cli(*args, code=2)
        criteria.write_text("Expected behavior")
        task = self.cli(*args)
        criteria.unlink()
        self.assertEqual(self.cli("coordinate", task["run"], code=1)["reason"], "criteria")
        self.cli("local-brief", task["run"], code=2)

    def test_explicit_decision_then_verified_completion_survives_restart(self):
        self.cli("local-test", self.run_id, "--", *self.runner(), code=2)
        self.cli("local-decide", self.run_id, "--verdict", "approve", data="{}", code=2)
        approved = self.decide()
        self.assertEqual((approved["status"], approved["next"]), ("approved", "test"))
        self.assertEqual(self.decide(), approved)
        self.decide("request-changes", code=2)
        done = self.cli("local-test", self.run_id, "--", *self.runner())
        self.assertEqual((done["status"], done["next"]), ("verified", "complete"))
        self.assertEqual(done["decision"], dict(owner=None, kind="complete", evidence="test-receipt"))
        self.assertEqual(done["verification"]["passed"], 2)
        self.assertEqual(done["verdict"], "approve")
        self.assertEqual(self.cli("coordinate", self.run_id), done)
        self.assertEqual(self.cli("local-check", self.run_id, data=self.report), done)
        self.cli("local-test", self.run_id, "--", *self.runner(), code=2)
        self.assertNotIn(b"KIT_TEST_LOG_DIR", self.state.read_bytes())

    def test_request_changes_is_terminal(self):
        result = self.decide("request-changes", code=1)
        self.assertEqual(result["next"], "stop")
        self.assertEqual(result["verdict"], "request-changes")
        self.decide(code=2)
        self.cli("local-test", self.run_id, "--", *self.runner(), code=2)

    def test_versioned_task_requires_observed_passes_and_retains_rework_evidence(self):
        doc = self.repo / ".git" / "rules.json"
        required = "test_drafts.Drafts.test_save"
        paths = ["source", "source.extra", "test_*.py"]
        doc.write_text(json.dumps([dict(id="SAVE", version=2, text="Persist drafts",
                                        tests=[required], paths=paths)]))
        project = tasks.save_project(self.db, "Inbox", doc)
        task = self.cli("task-start", "--rules", doc, "--project", project["project"],
                        "--objective", "Save")
        run = task["run"]
        for stage in ("design", "plan"):
            tasks.record(self.db, run, stage, doc)
        sample = self.repo / "test_drafts.py"
        runner = Path(__file__).resolve().parents[2] / "scripts/test-unittest.py"
        start = ["local-start", "--staged", "--repo", self.repo, "--task", run, "--criteria", doc]
        previous = []
        for body, expected in [("self.skipTest('unsupported')", "unverified"), ("pass", "verified")]:
            sample.write_text("import unittest\nclass Drafts(unittest.TestCase):\n"
                              "    def test_other(self): pass\n"
                              f"    def test_save(self): {body}\n")
            self.git("add", sample.name)
            review = self.cli(*start, *previous)
            rid = review["run"]
            brief = self.cli("local-brief", rid)
            self.assertEqual(brief["rules"][0]["paths"], paths)
            self.assertEqual(brief["rules"][0]["changed_paths"], ["source"])
            self.assertEqual(set(brief["paths"]), {"source", "test_drafts.py"})
            report = json.dumps(dict(attempt=review["attempt"], digest=review["digest"],
                                     reviewed=review["paths"], findings=[]))
            local.finish(self.db, rid, report)
            local.decide(self.db, rid, report, "approve")
            with self.db, self.assertRaisesRegex(sqlite3.IntegrityError, "rule"):
                self.db.execute("UPDATE local_reviews SET status='testing' WHERE run=?", (rid,))
            result = self.cli("local-test", rid, "--", sys.executable, "-B", str(runner),
                              code=1 if expected == "unverified" else 0)
            self.assertEqual(result["status"], expected)
            previous = ["--rework", rid]
        resumed = self.cli("resume", run)
        self.assertEqual(resumed["next"], "complete")
        self.assertEqual(resumed["review"]["verification"]["rules"],
                         [dict(id="SAVE", version=2, passed=[required], missing=[])])
        past = resumed["previous_reviews"][0]["verification"]
        self.assertEqual(past["rules"][0]["missing"], [required])
        self.assertEqual(past["passed"], 1)
        doc.write_text("changed")
        self.assertEqual(self.cli("resume", run, code=1)["status"], "stale")
        recovered = doc.with_name("recovered.json")
        self.cli("task-export", run, "--document", "criteria", "--output", recovered)
        self.assertEqual(json.loads(recovered.read_text())[0]["id"], "SAVE")
        self.assertEqual(doc.read_text(), "changed")
        self.assertEqual(self.cli("resume", run, code=1)["status"], "stale")
        history = self.cli("rule-history", "SAVE", "--name", "Inbox")
        self.assertEqual(history["scope"], "recorded")
        attempts = history["tasks"][0]["reviews"]
        self.assertEqual(attempts[0]["changed_paths"], ["source"])
        self.assertEqual([a["recorded_status"] for a in attempts], ["unverified", "verified"])
        self.assertEqual(attempts[0]["evidence"]["missing"], [required])
        self.assertEqual(attempts[1]["evidence"]["passed"], [required])
        self.assertEqual(attempts[1]["run"], rid)
        listing = self.cli("project-list", "--name", "Inbox")
        task = listing["projects"][0]["tasks"][0]
        self.assertEqual(task["review"], rid)
        self.assertEqual(task["recorded_review_status"], "verified")
        self.assertEqual(listing["scope"], "recorded")
        doc.unlink()
        fresh = self.cli("local-start", "--repo", self.repo, "--staged", "--task", run,
                         "--criteria", recovered, "--revalidate", rid)
        self.assertEqual(fresh["rules"][0]["tests"], [required])
        self.assertEqual(fresh["next"], "review")
        self.assertIsNone(fresh["verdict"])

    def test_absent_invalid_and_failing_evidence_cannot_complete(self):
        for kwargs, expected in [({"mode":"missing"}, "unverified"), ({"started":0}, "unverified"),
                                 ({"started":2**50}, "unverified"), ({"passed":0}, "unverified"),
                                 ({"passed":True}, "unverified"), ({"failed":1}, "failed"),
                                 ({"exit":1}, "failed"), ({"exit_code":1}, "failed")]:
            with self.subTest(kwargs=kwargs):
                task, report = self.checked()
                run = task["run"]
                local.decide(self.db, run, report, "approve")
                result = local.test(self.db, run, self.runner(**kwargs))
                self.assertEqual(result["status"], expected)
                self.assertEqual(result["next"], "stop")

    def test_reject_other_inputs_before_launch_and_changes_during_execution(self):
        self.decide()
        self.source.write_text("different")
        self.assertRaises(ValueError, local.test, self.db, self.run_id, self.runner())
        self.source.write_text("after")
        other = self.repo / "extra"
        other.write_text("untracked")
        self.assertRaises(ValueError, local.test, self.db, self.run_id, self.runner())
        other.unlink()
        self.assertEqual(local.test(self.db, self.run_id, self.runner("modify"))["status"],
                         "unverified")

    def test_committed_verification_rejects_staged_input_and_later_head(self):
        self.git("commit", "-qm", "review")
        task, report = self.checked("HEAD~1")
        run = task["run"]
        local.decide(self.db, run, report, "approve")
        self.source.write_text("other")
        self.git("add", "source")
        self.assertRaises(ValueError, local.test, self.db, run, self.runner())
        self.source.write_text("after")
        self.git("add", "source")
        self.assertEqual(local.test(self.db, run, self.runner())["next"], "complete")
        self.git("commit", "--allow-empty", "-qm", "later")
        self.assertEqual(self.cli("coordinate", run, code=1)["status"], "stale")

    def test_running_check_survives_restart_and_cancellation_rejects_late_evidence(self):
        self.decide()

        def during_check(repo, command, links):
            self.assertEqual(self.cli("coordinate", self.run_id)["next"], "reconcile")
            self.cli("local-test", self.run_id, "--", *self.runner(), code=2)
            self.cli("cancel", self.run_id)
            return dict(status="verified", reason=None, passed=1)

        with patch("runtime.vvkit.checks.execute", side_effect=during_check):
            self.assertRaises(ValueError, local.test, self.db, self.run_id, self.runner())
        self.assertEqual(self.cli("coordinate", self.run_id, code=1)["status"], "cancelled")
        self.decide(code=2)

    def test_failed_or_unavailable_test_cannot_be_overridden_by_a_verdict(self):
        self.decide()
        result = local.test(self.db, self.run_id, ["/does/not/exist"])
        self.assertEqual(result["status"], "unverified")
        self.assertEqual(self.decide(code=1)["status"], "unverified")
        self.assertRaises(ValueError, local.test, self.db, self.run_id, self.runner())
