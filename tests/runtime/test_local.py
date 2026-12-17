import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class LocalReviews(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)
        self.git("init", "-q")
        self.name = "a*[x]\nfile"
        self.path = self.repo / self.name
        self.path.write_text("unchanged\nold\n")
        self.git("add", ".")
        self.git("commit", "-qm", "base")
        self.path.write_text("unchanged\nnew\nsensitive text\n")
        self.git("add", ".")
        self.start = ["local-start", "--repo", tmp.name]

    def git(self, *args):
        return subprocess.check_output(["git", "-c", "core.fsmonitor=false",
            "-c", "user.name=Test", "-c", "user.email=t@example.invalid",
            "-c", "commit.gpgsign=false", *args], cwd=self.repo).strip()

    def cli(self, *args, data="", code=0):
        proc = subprocess.run([sys.executable, "-B", "-m", "runtime.vvkit", "--state",
                               str(self.repo / ".git/review.sqlite"), *args],
                              input=data, text=True, capture_output=True)
        self.assertEqual(proc.returncode, code, proc.stderr)
        if code == 2:
            return proc.stderr
        return json.loads(proc.stdout)

    def report(self, task, **changes):
        item = dict(path=self.name, side="new", line=2, quote="new", issue="Unexpected change")
        item.update(changes)
        return dict(attempt=task["attempt"], digest=task["digest"],
                    reviewed=task["paths"], findings=[item])

    def test_portable_roles_share_one_contract_across_guidance_levels(self):
        task = self.cli(*self.start, "--staged")
        run = task["run"]
        contracts = []
        for level in ("native", "minimal", "guided", "structured"):
            brief = self.cli("local-brief", run, "--guidance", level)
            self.assertEqual(brief.pop("guidance"), level)
            self.assertEqual(len(brief.pop("hints")), len(contracts))
            self.assertEqual(brief["role"], "reviewer")
            for rule in ("decomposition", "modularisation", "SOLID", "DRY", "YAGNI"):
                self.assertIn(rule, brief["objective"])
            self.assertNotIn(str(self.repo), json.dumps(brief))
            self.assertNotIn("sensitive text", json.dumps(brief))
            contracts.append(brief)
        self.assertTrue(all(b == contracts[0] for b in contracts))
        self.path.write_text("unrelated working copy")
        page = self.cli("local-lines", run, "--file", "0")
        self.assertEqual(page["path"], self.name)
        self.assertIsNone(page["next_offset"])
        self.assertEqual([row["quote"] for row in page["lines"]], ["old", "new", "sensitive text"])
        finding = dict(page["lines"][1], path=page["path"], issue="Unexpected change")
        report = json.dumps(dict(attempt=brief["attempt"], digest=brief["digest"],
                                 reviewed=[page["path"]], findings=[finding]))
        checked = self.cli("local-submit", run, data=report)
        inspection = self.cli("local-brief", run)
        self.assertEqual(inspection["receipt"], checked["receipt"])
        self.assertEqual(inspection["decision"], dict(owner="coordinator", kind="judge", evidence="checked-report"))
        self.assertEqual(inspection["role"], "coordinator")
        self.assertEqual(page, self.cli("local-lines", run, "--file", "0"))
        self.cli("local-decide", run, "--verdict", "approve", data=report)
        self.assertEqual(self.cli("local-brief", run)["role"], "verifier")
        self.cli("local-lines", run, "--file", "0", code=2)
        self.cli("cancel", run)
        self.cli("local-brief", run, code=2)

    def test_pages_use_only_assigned_committed_lines_and_stop_on_drift(self):
        self.path.write_text("unchanged\n" + "row\n" * 100)
        self.git("commit", "-qam", "replace")
        task = self.cli(*self.start, "--base", "HEAD~1")
        run = task["run"]
        for index in ("-1", "1", self.name):
            self.cli("local-lines", run, "--file", index, code=2)
        first = self.cli("local-lines", run, "--file", "0")
        self.assertEqual(first["next_offset"], 100)
        last = self.cli("local-lines", run, "--file", "0", "--offset", "100")
        self.assertEqual(last["lines"], [dict(side="new", line=101, quote="row")])
        self.assertIsNone(last["next_offset"])
        for offset in ("-1", "101"):
            self.cli("local-lines", run, "--file", "0", "--offset", offset, code=2)
        self.git("commit", "--allow-empty", "-qm", "advance")
        self.cli("local-lines", run, "--file", "0", code=2)
        self.cli("local-brief", run, code=2)

    def test_compare_preserves_disagreement_and_duplicate_claims_without_deciding(self):
        left, right = [self.cli(*self.start, "--staged") for _ in range(2)]
        one = self.report(left)
        two = self.report(right, issue="Different cause")
        one["findings"].append(dict(one["findings"][0]))
        two["findings"].append(self.report(right, side="old", quote="old")["findings"][0])
        for task, report in [(left, one), (right, two)]:
            self.cli("local-submit", task["run"], data=json.dumps(report))
        command = ["local-compare", left["run"], right["run"]]
        result = self.cli(*command, data=json.dumps([one, two]))
        self.assertEqual(result["groups"], [
            dict(left=[0, 1], right=[0], same_text=False),
            dict(left=[], right=[1], same_text=False)])
        self.assertEqual(result["decision"]["kind"], "judge")
        self.assertNotIn("Different cause", json.dumps(result))
        self.assertNotIn("quote", json.dumps(result))
        for task in (left, right):
            self.assertEqual(self.cli("coordinate", task["run"])["next"], "inspect")
        self.cli(*command, data=json.dumps([two, one]), code=2)
        two["findings"][0]["issue"] = "mutated"
        self.cli(*command, data=json.dumps([one, two]), code=2)
        self.cli("local-compare", left["run"], left["run"], data=json.dumps([one, one]), code=2)

    def test_identical_reports_do_not_grant_approval_and_stale_pairs_stop(self):
        tasks = [self.cli(*self.start, "--staged") for _ in range(2)]
        reports = [self.report(task) for task in tasks]
        for task, report in zip(tasks, reports):
            self.cli("local-submit", task["run"], data=json.dumps(report))
        command = ["local-compare", *(task["run"] for task in tasks)]
        result = self.cli(*command, data=json.dumps(reports))
        self.assertEqual(result["groups"], [dict(left=[0], right=[0], same_text=True)])
        self.assertEqual(result["next"], "inspect")
        self.path.write_text("changed")
        self.git("add", ".")
        self.cli(*command, data=json.dumps(reports), code=2)

    def test_compare_rejects_current_but_different_snapshots_and_decided_runs(self):
        self.git("commit", "-qm", "change")
        self.path.write_text("next change")
        self.git("add", ".")
        tasks = [self.cli(*self.start, *target) for target in
                 [("--base", "HEAD~1"), ("--staged",), ("--staged",)]]
        reports = [dict(self.report(task), findings=[]) for task in tasks]
        for task, report in zip(tasks, reports):
            self.cli("local-submit", task["run"], data=json.dumps(report))
        self.cli("local-compare", tasks[0]["run"], tasks[1]["run"],
                 data=json.dumps(reports[:2]), code=2)
        command = ["local-compare", tasks[1]["run"], tasks[2]["run"]]
        self.assertEqual(self.cli(*command, data=json.dumps(reports[1:]))["groups"], [])
        self.cli("local-decide", tasks[1]["run"], "--verdict", "approve", data=json.dumps(reports[1]))
        self.cli(*command, data=json.dumps(reports[1:]), code=2)

    def test_staged_only_and_restart(self):
        task = self.cli(*self.start, "--staged")
        self.assertEqual(task["paths"], [self.name])
        self.path.write_text("working copy only")
        report = self.report(task)
        result = self.cli("local-submit", task["run"], data=json.dumps(report))
        self.assertEqual((result["status"], result["next"]), ("checked", "inspect"))
        self.assertEqual(self.cli("coordinate", task["run"]), result)
        self.assertEqual(self.cli("resume", task["run"]), result)
        self.cli("local-submit", task["run"], data=json.dumps(report), code=2)
        self.assertNotIn(b"sensitive text", (self.repo / ".git/review.sqlite").read_bytes())
        self.git("add", ".")
        self.assertEqual(self.cli("coordinate", task["run"], code=1)["status"], "stale")

    def test_wrong_path_side_line_quote_and_coverage(self):
        for changes in ({"path": "../bad"}, {"line":1, "quote":"unchanged"},
                        {"side":"old"}, {"line":True}, {"quote":"wrong"}, {"issue":" "}):
            with self.subTest(changes=changes):
                task = self.cli(*self.start, "--staged")
                result = self.cli("local-submit", task["run"],
                                  data=json.dumps(self.report(task, **changes)), code=1)
                self.assertEqual(result["status"], "failed")
        task = self.cli(*self.start, "--staged")
        report = self.report(task)
        report.update(reviewed=[], findings=[])
        self.assertEqual(self.cli("local-submit", task["run"], data=json.dumps(report),
                                  code=1)["status"], "failed")

    def test_committed_only_and_deletion(self):
        self.git("rm", "-qf", "--", self.name)
        self.git("commit", "-qm", "delete")
        task = self.cli(*self.start, "--base", "HEAD~1")
        self.path.write_text("new")
        self.git("add", ".")
        report = self.report(task, side="old", quote="old")
        self.assertEqual(self.cli("local-submit", task["run"],
                                  data=json.dumps(report))["status"], "checked")
        self.git("commit", "-qm", "restore")
        self.assertEqual(self.cli("status", task["run"], code=1)["status"], "stale")

    def test_no_external_dispatch_replay_or_late_submission(self):
        task = self.cli(*self.start, "--staged")
        run = task["run"]
        self.cli("dispatch", run, "--allow-model", "openai/gpt-6-sol", code=2)
        report = self.report(task)
        self.cli("local-submit", run, data=json.dumps(dict(report, attempt="another")), code=2)
        self.cli("local-submit", run, data=json.dumps(dict(report, digest="another")), code=2)
        self.cli("local-submit", run, data='{"findings":[], "findings":[]}', code=2)
        self.cli("cancel", run)
        self.cli("local-submit", run, data=json.dumps(report), code=2)
        self.assertEqual(self.cli("coordinate", run, code=1)["status"], "cancelled")

    def test_no_findings_empty_scope_and_binary(self):
        task = self.cli(*self.start, "--staged")
        report = dict(self.report(task), findings=[])
        self.assertEqual(self.cli("local-submit", task["run"],
                                  data=json.dumps(report))["status"], "checked")
        self.cli(*self.start, "--base", "HEAD", code=2)
        self.path.write_bytes(b"binary\0data")
        self.git("add", ".")
        self.cli(*self.start, "--staged", code=2)

    def test_receipt_rejects_modified_issue_with_valid_citation(self):
        task = self.cli(*self.start, "--staged")
        run = task["run"]
        report = self.report(task)
        self.cli("local-submit", run, data=json.dumps(report))
        self.assertEqual(self.cli("local-check", run, data=json.dumps(report))["next"], "inspect")
        report["findings"][0]["issue"] = "A different claim"
        self.cli("local-check", run, data=json.dumps(report), code=2)

    def test_directory_replacement_cannot_borrow_child_line(self):
        self.path.unlink()
        self.path.mkdir()
        (self.path / "child").write_text("child contents\n")
        self.git("add", "-A")
        task = self.cli(*self.start, "--staged")
        forged = self.report(task, line=1, quote="child contents")
        self.assertEqual(self.cli("local-submit", task["run"], data=json.dumps(forged),
                                  code=1)["reason"], "citation")

    def test_inherited_git_variables_cannot_redirect_scope(self):
        import os
        from unittest.mock import patch
        with patch.dict(os.environ, GIT_INDEX_FILE=str(self.repo / ".git/missing-index")):
            task = self.cli(*self.start, "--staged")
        self.assertEqual(self.cli("status", task["run"])["status"], "pending")
