"""Recheck one recorded candidate against the untouched baseline and a separate oracle."""
import argparse
from contextlib import closing
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from runtime.vvkit import edit


def verify(repo, receipt):
    branch = receipt.get("branch")
    if receipt["status"] != "verified" or branch != "vvkit/" + receipt["run"]:
        raise ValueError("expected a passing edit receipt")
    base = receipt["base"]
    commit = receipt["commit"]
    if (edit.git(repo, "branch", "--show-current") != "baseline"
            or edit.git(repo, "rev-parse", "HEAD") != base
            or edit.git(repo, "status", "--porcelain")
            or edit.git(repo, "rev-parse", branch) != commit
            or edit.git(repo, "rev-parse", commit+"^") != base
            or edit.git(repo, "diff", "--name-only", base, commit) != "pricing.py"):
        raise ValueError("unexpected project, branch, revision or scope")
    with tempfile.TemporaryDirectory() as temp:
        clone = Path(temp) / "check"
        edit.git(repo, "clone", "-q", "--no-local", "--", str(repo), str(clone))
        for revision, expected in ((base, 4), (commit, 0)):
            edit.git(clone, "checkout", "-q", "--detach", revision)
            counts = edit.check(clone, Path("checks.py"))
            if counts["ran"] != 7 or counts["failed"] != expected:
                raise ValueError("unexpected regression results")
            print(revision[:7], counts, flush=True)
        subprocess.run([sys.executable, "-I", "-B", "-S", Path(__file__).with_name("oracle.py"),
                        clone], check=True, timeout=30)
    print(edit.git(repo, "diff", base, commit))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lab", type=Path)
    parser.add_argument("run")
    args = parser.parse_args()
    uri = (args.lab / "runs.sqlite").resolve().as_uri() + "?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as db:
        db.row_factory = sqlite3.Row
        verify(args.lab.resolve() / "project", edit.read(db, args.run))
