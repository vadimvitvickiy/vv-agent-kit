import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class ReviewScope(unittest.TestCase):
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
