import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class ReviewScope(unittest.TestCase):
    def test_impact_separates_historical_links_and_unmatched_changes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            repo = root / "repo"
            repo.mkdir()

            def git(*args):
                subprocess.check_call(["git", "-c", "core.fsmonitor=false", "-c", "user.name=Test",
                                       "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false",
                                       *args], cwd=repo)

            def call(*args):
                cmd = [sys.executable, "-B", "-m", "runtime.vvkit", "--state", root / "db", *args]
                return json.loads(subprocess.check_output(cmd))

            git("init", "-q")
            (repo / "old").write_text("before")
            git("add", "old")
            git("commit", "-qm", "base")
            git("mv", "old", "new")
            (repo / "new").write_text("after")
            (repo / "extra").write_text("private change")
            doc = root / "input"
            doc.write_text("context")
            project = call("project-save", "--name", "Inbox", "--context", doc)["project"]
            rule = dict(id="SAVE", text="Persist", version=1, tests=["save"], paths=["old"])
            start = ["task-start", "--objective", "Save", "--rules", doc, "--project", project]
            doc.write_text(json.dumps([rule]))
            old = call(*start)["run"]
            doc.write_text(json.dumps([dict(rule, paths=["new"], version=2, tests=["save_v2"]),
                                       dict(id="LOAD", text="Restore", version=1, tests=["load"])]))
            new = call(*start)["run"]
            args = ["rule-impact", "--base", "HEAD", "--repo", repo, "--name"]
            result = call(*args, "Inbox")
            self.assertEqual(result["scope"]["staged"], ["new", "old"])
            self.assertEqual(result["scope"]["unstaged"], ["new"])
            self.assertEqual(result["scope"]["untracked"], ["extra"])
            self.assertEqual(result["candidates"], [
                dict(id="SAVE", version=2, run=new, paths=["new"], tests=["save_v2"])])
            self.assertEqual(result["historical"], [
                dict(id="SAVE", version=1, run=old, paths=["old"])])
            self.assertEqual(result["unmatched_paths"], ["extra", "old"])
            self.assertEqual(result["rules_without_paths"], ["LOAD"])
            self.assertNotIn("private change", str(result))
            self.assertEqual(call(*args, "Other")["candidates"], [])
            self.assertEqual(len(call("task-list")["tasks"]), 2)

    def test_preserves_distinct_layers_and_unusual_paths(self):
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            def git(*args):
                return subprocess.check_output(
                    ["git", "-c", "core.fsmonitor=false", "-c", "user.name=Test",
                     "-c", "user.email=test@example.invalid", "-c", "commit.gpgsign=false",
                     *args], cwd=repo, text=True).strip()

            git("init", "-q")
            file = repo / "mixed.txt"
            file.write_text("initial")
            git("add", ".")
            git("commit", "-qm", "base")
            base = git("rev-parse", "HEAD")
            git("config", "diff.ignoreSubmodules", "all")
            file.write_text("worker")
            git("commit", "-qam", "worker")
            file.write_text("staged")
            git("add", ".")
            git("update-index", "--add", "--cacheinfo", "160000", base, "vendor")
            file.write_text("pending")
            (repo / "new\nfile").write_text("private content")
            cmd = [sys.executable, "-m", "runtime.vvkit", "scope",
                   "--repo", directory, "--base", base]
            report = json.loads(subprocess.check_output(cmd))
            self.assertEqual(report["committed"], ["mixed.txt"])
            self.assertEqual(report["staged"], ["mixed.txt", "vendor"])
            self.assertEqual(report["unstaged"], ["mixed.txt", "vendor"])
            self.assertEqual(report["untracked"], ["new\nfile"])
            self.assertNotIn("private content", str(report))
            self.assertEqual(git("show", ":mixed.txt"), "staged")
            self.assertEqual(file.read_text(), "pending")
