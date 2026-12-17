import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from runtime.vvkit import edit, profiles, review

EXAMPLE = Path(__file__).resolve().parents[2] / "examples/parcel"


class ProjectEditing(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name) / "parcel"
        subprocess.run([sys.executable, "-I", "-B", EXAMPLE / "create.py", self.repo],
                       check=True, stdout=subprocess.DEVNULL)
        self.db = review.connect(Path(tmp.name) / "db")
        self.addCleanup(self.db.close)
        self.brief = self.repo / "brief.txt"
        self.digest = hashlib.sha256(self.brief.read_bytes()).hexdigest()
        self.base = edit.git(self.repo, "rev-parse", "HEAD")
        route = patch.object(edit.host, "check_route")
        route.start()
        self.addCleanup(route.stop)

    def trial(self, expression):
        with patch.object(edit.host, "invoke", return_value={"expression": expression}) as worker:
            result = edit.run(self.db, self.repo, "pricing.py", "checks.py", "extra_blocks",
                              self.brief, profiles.HARNESS_MODEL, self.digest)
            self.assertNotIn("def postage", worker.call_args.args[1])
            self.assertEqual(edit.read(self.db, result["run"]), result)
            return result

    def test_two_runs_start_from_the_same_baseline(self):
        original = (self.repo / "pricing.py").read_bytes()
        (self.repo / "scratch").write_text("keep")
        first = self.trial("(grams - included + block - 1) // block")
        second = self.trial("-((included - grams) // block)")
        self.assertNotEqual(first["branch"], second["branch"])
        for result in (first, second):
            self.assertEqual(result["status"], "verified")
            self.assertEqual(result["before"]["failed"], 4)
            self.assertEqual(result["after"]["failed"], 0)
            self.assertEqual(edit.git(self.repo, "rev-parse", result["branch"]+"^"), self.base)
            self.assertEqual(edit.git(self.repo, "diff", "--name-only", self.base, result["branch"]),
                             "pricing.py")
        self.assertEqual((self.repo / "pricing.py").read_bytes(), original)
        self.assertEqual((self.repo / "scratch").read_text(), "keep")
        self.assertEqual(edit.git(self.repo, "branch", "--show-current"), "baseline")

    def test_failed_edit_never_publishes(self):
        self.assertEqual(self.trial("0")["status"], "rejected")
        self.assertEqual(self.trial("grams // 0")["reason"], "invalid_check")
        self.assertEqual(self.trial("round(grams)")["reason"], "invalid_proposal")
        self.assertEqual(edit.git(self.repo, "branch", "--list", "vvkit/*"), "")

    def test_changed_brief_is_not_dispatched(self):
        self.brief.write_text("changed")
        with patch.object(edit.host, "invoke") as worker:
            with self.assertRaisesRegex(ValueError, "digest"):
                edit.run(self.db, self.repo, "pricing.py", "checks.py", "extra_blocks",
                         self.brief, profiles.HARNESS_MODEL, self.digest)
            worker.assert_not_called()

    def test_invalid_proposals_are_rejected(self):
        source = (self.repo / "pricing.py").read_text()
        for value in ["foo()", "1 ** 99", "other", "grams + 1\n", "grams.real", "True", "grams / 3"]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                edit.replacement(source, "extra_blocks", {"expression": value})
