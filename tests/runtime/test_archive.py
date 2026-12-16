import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[2]


class PortableArchive(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.directory = Path(tmp.name)
        self.archive = self.directory / "portable kit.pyz"
        self.builder = [sys.executable, "-I", "-S", ROOT / "scripts/build-runtime.py"]
        subprocess.run([*self.builder, self.archive], cwd=self.directory, check=True)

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
                self.assertTrue(name in ("LICENSE", "__main__.py") or
                                (name.startswith("vvkit/") and name.endswith(".py")), name)
        second.write_text("keep my file")
        result = subprocess.run([*self.builder, second], capture_output=True)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(second.read_text(), "keep my file")
