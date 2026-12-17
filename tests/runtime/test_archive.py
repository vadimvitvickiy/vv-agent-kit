import hashlib
import json
import sqlite3
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

from runtime.vvkit import guides


ROOT = Path(__file__).resolve().parents[2]


class PortableArchive(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.directory = Path(tmp.name)
        self.archive = self.directory / "portable kit.pyz"
        self.builder = [sys.executable, "-I", "-S", ROOT / "scripts/build-runtime.py"]
        subprocess.run([*self.builder, self.archive], cwd=self.directory, check=True)

    def test_development_task_survives_host_and_document_changes(self):
        state = self.directory / "tasks.sqlite"
        source = [sys.executable, "-B", "-m", "runtime.vvkit"]
        archive = [sys.executable, "-I", "-S", self.archive]

        def call(*args, launcher=archive, expected=0):
            result = subprocess.run([*launcher, "--state", state, *args], capture_output=True,
                                    cwd=ROOT if launcher == source else self.directory)
            self.assertEqual(result.returncode, expected, result.stderr)
            if expected == 0:
                return json.loads(result.stdout)

        doc = self.directory / "input.md"
        doc.write_text("Use local persistence")
        save = ["project-save", "--name", "Inbox", "--context", doc]
        project = call(*save, launcher=source)["project"]
        self.assertEqual(call(*save)["project"], project)
        doc.write_text("Recover after restart")
        self.assertNotEqual(call(*save)["project"], project)
        start = ["task-start", "--objective", "Save drafts", "--criteria", doc, "--project"]
        call(*start, "unknown", expected=2)
        task = call(*start, project)
        run = task["run"]
        self.assertEqual(call("task-list", launcher=source)["tasks"],
                         [dict(run=run, name="Inbox", objective="Save drafts", review=None)])
        self.assertEqual(task["next"], "design")
        record = ["task-record", run, "--file", doc, "--stage"]
        call(*record, "plan", expected=2)
        doc.write_text("Store drafts in SQLite")
        design = call(*record, "design")
        self.assertEqual(design["next"], "plan")
        self.assertEqual(call(*record, "design"), design)
        doc.write_text("Add store and wire editor")
        call(*record, "design", expected=2)
        planned = call(*record, "plan")
        doc.unlink()
        call("dispatch", run, expected=2)
        self.assertEqual(call("resume", run, launcher=source), planned)
        self.assertEqual(call("coordinate", run), planned)
        self.assertEqual(planned["context"], "Use local persistence")
        self.assertEqual(planned["criteria"], "Recover after restart")
        self.assertEqual(planned["design"], "Store drafts in SQLite")
        self.assertEqual(planned["plan"], "Add store and wire editor")
        self.assertEqual(planned["next"], "implement")
        doc.write_text('[{"id":"save","role":"developer","objective":"Persist drafts","profile":"dev"}]')
        profiles = self.directory / "profiles.json"
        profiles.write_text('{"dev":{"runtime":"external","model":"local/small","guidance":"guided"}}')
        scheduled = call("--profiles", profiles, "task-schedule", run, "--file", doc, launcher=source)
        profiles.unlink()
        self.assertEqual(call("guide", scheduled["guide"])["name"], "delegating-work")
        brief = call("task-claim", run, "save", "--worker", "inline")
        self.assertEqual(brief["requested"]["model"], "local/small")
        self.assertEqual(brief["guidance"], "guided")
        self.assertEqual(call("task-brief", run, brief["attempt"], launcher=source), brief)
        call("dispatch", run, expected=2)

    def ledger_call(self, *args, expected=0):
        result = subprocess.run([sys.executable, "-I", "-S", self.archive, "--state",
                                 self.directory / "tasks.sqlite", *args],
                                cwd=self.directory, capture_output=True)
        self.assertEqual(result.returncode, expected, result.stderr)
        if not expected:
            return json.loads(result.stdout)

    def test_rule_versions_survive_project_edits_and_reject_partial_registration(self):
        doc = self.directory / "input"
        call = self.ledger_call
        doc.write_text("Original context")
        save = ["project-save", "--name", "Inbox", "--context", doc]
        project = call(*save)["project"]
        start = ["task-start", "--objective", "Save", "--rules", doc, "--project"]
        rule = dict(id="SAVE", version=1, text="Persist", tests=["test_save"], paths=["src/draft.py"])
        doc.write_text(json.dumps([rule]))
        original = call(*start, project)
        doc.write_text("Changed context")
        project = call(*save)["project"]
        for invalid in ([], [rule, rule], [dict(rule, version=True)], [dict(rule, tests=[])],
                        [dict(rule, paths=["../draft"])], [dict(rule, paths=["/outside"])],
                        [dict(rule, paths=["a", "a"])], [dict(rule, paths="a")],
                        [dict(rule, tests=["renamed"])], [dict(rule, text="Changed")],
                        [dict(rule, id="OTHER", version=2), dict(rule, text="Changed")]):
            doc.write_text(json.dumps(invalid))
            call(*start, project, expected=2)
        doc.write_text(json.dumps([dict(rule, paths=["src/renamed.py"])]))
        moved = call(*start, project)
        doc.write_text(json.dumps([dict(rule, id="OTHER"), dict(rule, version=2, text="Changed")]))
        self.assertEqual(call(*start, project)["rules"][1]["version"], 2)
        doc.write_text(json.dumps([rule]))
        call(*start, project, expected=2)
        self.assertEqual(call("resume", original["run"]), original)
        self.assertEqual(len(call("task-list")["tasks"]), 3)
        history = call("rule-history", "SAVE", "--name", "Inbox")
        self.assertEqual([entry["version"] for entry in history["tasks"]], [2, 1, 1])
        self.assertEqual(history["tasks"][1]["run"], moved["run"])
        self.assertEqual(history["tasks"][1]["paths"], ["src/renamed.py"])
        self.assertEqual(history["tasks"][2]["paths"], ["src/draft.py"])
        self.assertEqual(history["tasks"][0]["reviews"], [])
        self.assertEqual(call("rule-history", "SAVE", "--name", "Other")["tasks"], [])

    def test_project_inventory_recovers_context_and_work_without_original_files(self):
        doc = self.directory / "input"
        call = self.ledger_call
        doc.write_text("Private context")
        save = ["project-save", "--name", "Inbox", "--context", doc]
        original = call(*save)
        call("project-save", "--name", "Other", "--context", doc)
        start = ["task-start", "--objective", "Save", "--rules", doc, "--project"]
        rule = dict(id="SAVE", text="Private rule", tests=["check"], version=1)
        doc.write_text(json.dumps([rule]))
        run = call(*start, original["project"])["run"]
        for stage in ("design", "plan"):
            call("task-record", run, "--stage", stage, "--file", doc)
        doc.write_text('[{"id":"save","role":"developer","objective":"Private step"}]')
        call("task-schedule", run, "--file", doc)
        claim = call("task-claim", run, "save", "--worker", "inline")
        doc.write_text("New private context")
        project = call(*save)["project"]
        doc.write_text(json.dumps([dict(rule, version=2)]))
        call(*start, project)
        doc.unlink()
        self.assertEqual(len(call("project-list")["projects"]), 3)
        self.assertEqual(call("project-list", "--name", "Other")["projects"][0]["tasks"], [])
        listing = call("project-list", "--name", "Inbox")
        self.assertNotIn("private", json.dumps(listing).lower())
        self.assertEqual(len(listing["projects"]), 2)
        current, previous = listing["projects"]
        self.assertEqual(current["tasks"][0]["superseded_rules"], [])
        old = previous["tasks"][0]
        self.assertEqual(old["run"], run)
        self.assertEqual(old["open_attempts"][0]["attempt"], claim["attempt"])
        self.assertEqual(old["superseded_rules"], [dict(id="SAVE", version=1, latest=2)])
        self.assertEqual(call("resume", run)["next"], "reconcile")
        self.assertEqual(call("project-show", previous["project"]), dict(original, context="Private context"))
        call("project-show", "unknown", expected=2)

    def test_architecture_decision_is_pinned_before_design_and_reaches_workers(self):
        call = self.ledger_call
        doc = self.directory / "input"
        doc.write_text("Preserve drafts")
        project = call("project-save", "--name", "Inbox", "--context", doc)["project"]
        run = call("task-start", "--objective", "Save", "--criteria", doc, "--project", project)["run"]
        assessment = dict(choice="refactor-first", boundary="DraftStore", rationale="Two writers",
                          regression="Reopen a saved draft", observability="Trace commit and reload")
        args = ["task-assess", run, "--file", doc]
        doc.write_text("{}")
        call(*args, expected=2)
        doc.write_text(json.dumps(assessment))
        self.assertEqual(call(*args), call(*args))
        doc.write_text(json.dumps(dict(assessment, choice="extend")))
        call(*args, expected=2)
        for stage in ("design", "plan"):
            call("task-record", run, "--stage", stage, "--file", doc)
        doc.write_text('[{"id":"extract","role":"refactor","objective":"Extract store"}]')
        call("task-schedule", run, "--file", doc)
        claim = call("task-claim", run, "extract", "--worker", "local")
        self.assertEqual(claim["architecture"], assessment)
        trace = call("trace", claim["attempt"])
        self.assertEqual(trace["task"], run)
        self.assertEqual([e["event"] for e in trace["events"]],
                         ["task.started", "architecture.refactor-first", "design.recorded",
                          "plan.recorded", "schedule.created", "assignment.claimed"])
        self.assertNotIn("Two writers", json.dumps(trace))

    def test_export_restores_exact_bytes_without_overwriting_files(self):
        call = self.ledger_call
        doc = self.directory / "input"
        doc.write_bytes(b"private context\r\n")
        project = call("project-save", "--name", "Inbox", "--context", doc)["project"]
        original = "Résumé\r\nno trailing newline".encode()
        doc.write_bytes(original)
        task = call("task-start", "--objective", "Save", "--criteria", doc, "--project", project)
        run = task["run"]
        doc.unlink()
        export = ["task-export", run, "--output", doc, "--document"]
        call(*export, "plan", expected=2)
        self.assertFalse(doc.exists())
        result = call(*export, "criteria")
        self.assertEqual(doc.read_bytes(), original)
        self.assertEqual(result["bytes"], len(original))
        self.assertEqual(result["sha256"], task["criteria_sha256"])
        self.assertEqual(doc.stat().st_mode & 0o077, 0)
        self.assertNotIn("Résumé", str(result))
        call(*export, "context", expected=2)
        self.assertEqual(doc.read_bytes(), original)
        doc.unlink()
        target = self.directory / "target"
        doc.symlink_to(target)
        call(*export, "criteria", expected=2)
        self.assertFalse(target.exists())
        doc.unlink()
        call(*export, "context")
        self.assertEqual(doc.read_bytes(), b"private context\r\n")
        doc.unlink()
        with sqlite3.connect(self.directory / "tasks.sqlite") as db:
            db.execute("UPDATE tasks SET criteria='corrupt' WHERE run=?", (run,))
            db.execute("UPDATE projects SET context='corrupt' WHERE project=?", (project,))
        call(*export, "context", expected=2)
        self.assertFalse(doc.exists())
        call(*export, "criteria", expected=2)
        self.assertFalse(doc.exists())

    def test_offline_coordination_does_not_depend_on_provider_modules(self):
        minimal = self.directory / "without-workers.pyz"
        clients = {"chat", "codex", "deepseek", "external", "harness", "opencode", "process"}
        with ZipFile(self.archive) as source, ZipFile(minimal, "x") as target:
            for name in source.namelist():
                if Path(name).stem not in clients:
                    target.writestr(name, source.read(name))
        command = [sys.executable, "-I", "-S", minimal]

        def call(*args, expected=0):
            result = subprocess.run([*command, *args], cwd=self.directory, capture_output=True)
            self.assertEqual(result.returncode, expected, result.stderr)
            return json.loads(result.stdout) if result.stdout else None

        offline = call("start")["run"]
        call("dispatch", offline)
        self.assertEqual(call("coordinate", offline)["next"], "complete")
        remote = call("start", "--profile", "codex")
        call("dispatch", remote["run"], "--allow-model", remote["route"]["model"], expected=2)
        self.assertEqual(call("coordinate", remote["run"], expected=1)["status"], "unverified")

    def test_portable_guides_match_source_without_host_overrides_or_state(self):
        command = [sys.executable, "-I", "-S", self.archive, "guide"]

        def read(*args):
            return json.loads(subprocess.check_output([*command, *args], cwd=self.directory))

        index = read()
        architecture = "applying-architecture-principles"
        self.assertIn("Liskov substitution", read(architecture)["body"])
        for workflow in ("designing-changes", "planning-changes", "reviewing-code", "reflecting-on-changes"):
            self.assertIn("guide " + architecture, read(workflow)["body"])
        self.assertIn("task-start", read("planning-changes")["body"])
        self.assertIn("rule-history", read("planning-changes", "--reference", "executing-a-plan.md")["body"])
        self.assertIn("review.verification.rules", read("verifying-changes")["body"])
        self.assertEqual(index, guides.read())
        self.assertNotIn("body", index)
        for name in index["guides"]:
            main = read(name)
            self.assertEqual(main, guides.read(name))
            for file in main["references"]:
                entry = read(name, "--reference", file)
                self.assertEqual(entry, guides.read(name, file))
                self.assertIn("references/" + file, main["body"])
                self.assertNotIn(entry["body"], main["body"])
            for file in [None, *main["references"]]:
                entry = guides.read(name, file)
                self.assertEqual(entry["sha256"], hashlib.sha256(entry["body"].encode()).hexdigest())
                self.assertNotRegex(entry["body"], r"vvkit:|CLAUDE_CODE|\.claude/|KIT_SUBAGENT_MODEL_GATE")
        for args in (["../LICENSE"], ["--reference", "host.md"],
                     ["reviewing-code", "--reference", "../LICENSE"]):
            result = subprocess.run([*command, *args], cwd=self.directory, capture_output=True)
            self.assertEqual(result.returncode, 2)
        self.assertFalse((self.directory / ".agents").exists())

    def test_isolated_archive_resumes_checkout_and_preserves_exit_codes(self):
        state = self.directory / "test.sqlite"
        source = [sys.executable, "-B", "-m", "runtime.vvkit", "--state", state]
        standalone = [sys.executable, "-I", "-S", self.archive, "--state", state]
        root = json.loads(subprocess.check_output([*source, "start", "--fixture", "corrected"],
                                                  cwd=ROOT))["run"]
        subprocess.run([*standalone, "dispatch", root], cwd=self.directory, capture_output=True,
                       check=True)
        result = subprocess.run([*standalone, "coordinate", root], cwd=self.directory,
                                capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        verified = json.loads(result.stdout)
        self.assertEqual(verified["status"], "verified")
        recovered = subprocess.check_output([*source, "coordinate", root], cwd=ROOT)
        self.assertEqual(verified, json.loads(recovered))
        record = subprocess.check_output([*standalone, "start"], cwd=self.directory)
        cancelled = json.loads(record)["run"]
        subprocess.check_output([*source, "cancel", cancelled], cwd=ROOT)
        stopped = subprocess.run([*standalone, "coordinate", cancelled], cwd=self.directory,
                                 capture_output=True)
        self.assertEqual(stopped.returncode, 1)
        self.assertEqual(json.loads(stopped.stdout)["next"], "stop")
        invalid = subprocess.run([*standalone, "coordinate", "unknown"], cwd=self.directory,
                                 capture_output=True)
        self.assertEqual(invalid.returncode, 2)

    def test_isolated_archive_reviews_staged_git_without_any_plugin(self):
        project = self.directory / "project"
        project.mkdir()
        git = ["git", "-c", "core.fsmonitor=false", "-c", "commit.gpgsign=false",
               "-c", "user.name=Test", "-c", "user.email=t@example.invalid"]
        subprocess.check_call([*git, "init", "-q"], cwd=project)
        subprocess.check_call([*git, "commit", "-qm", "base", "--allow-empty"], cwd=project)
        (project / "job.py").write_text("run()\n")
        subprocess.check_call([*git, "add", "job.py"], cwd=project)
        state = self.directory / "local.sqlite"
        standalone = [sys.executable, "-I", "-S", self.archive, "--state", state]
        start = subprocess.check_output([*standalone, "local-start", "--repo", project, "--staged"],
                                        cwd=self.directory)
        run = json.loads(start)["run"]
        source = [sys.executable, "-B", "-m", "runtime.vvkit", "--state", state]
        brief = json.loads(subprocess.check_output([*source, "local-brief", run], cwd=ROOT))
        page = subprocess.check_output([*standalone, "local-lines", run, "--file", "0"], cwd=project)
        self.assertEqual(json.loads(page)["digest"], brief["digest"])
        self.assertEqual(json.loads(page)["lines"], [dict(side="new", line=1, quote="run()")])

    def test_reproducible_archive_excludes_local_state_and_refuses_overwrite(self):
        second = self.directory / "second.pyz"
        subprocess.run([*self.builder, second], check=True)
        self.assertEqual(self.archive.read_bytes(), second.read_bytes())
        with ZipFile(second) as archive:
            for name in archive.namelist():
                self.assertTrue(name in ("LICENSE", "__main__.py", "guides.json") or
                                (name.startswith("vvkit/") and name.endswith(".py")), name)
        second.write_text("keep my file")
        result = subprocess.run([*self.builder, second], capture_output=True)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(second.read_text(), "keep my file")
