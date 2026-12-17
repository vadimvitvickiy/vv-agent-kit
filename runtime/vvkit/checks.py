"""Run an explicitly supplied local check and inspect its private test receipt."""
import json
import subprocess
import tempfile
import time
from pathlib import Path

from . import rules
from .host import child_environment
from .profiles import unique


def read_receipt(path, started, ended):
    missing = {"status": "unverified", "reason": "receipt"}
    try:
        if path.is_symlink() or not path.is_file() or path.stat().st_size > 4096:
            return missing
        data = json.loads(path.read_bytes(), object_pairs_hook=unique)
    except (OSError, ValueError, RecursionError):
        return missing
    fields = ("started", "passed", "failed", "exit")
    if (not isinstance(data, dict) or any(type(data.get(k)) is not int for k in fields)
            or not started <= data["started"] <= ended
            or data["passed"] < 0 or data["failed"] < 0):
        return missing
    counts = {k: data[k] for k in fields}
    if data["exit"] or data["failed"]:
        return dict(counts, status="failed", reason="tests")
    if not data["passed"]:
        return dict(counts, status="unverified", reason="empty")
    return dict(counts, status="verified", reason=None)


def match_tests(path, receipt, links):
    try:
        if path.is_symlink() or not path.is_file() or path.stat().st_size > 1024 * 1024:
            raise ValueError("missing or oversized test IDs")
        passed = json.loads(path.read_bytes())
        if (not isinstance(passed, list) or len(passed) != receipt["passed"]
                or not all(map(rules.valid_test, passed)) or len(set(passed)) != len(passed)):
            raise ValueError("inconsistent test IDs")
    except (OSError, ValueError, RecursionError):
        return dict(receipt, status="unverified", reason="test-ids")
    coverage = rules.coverage(links, set(passed))
    if any(rule["missing"] for rule in coverage):
        return dict(receipt, status="unverified", reason="missing-tests", rules=coverage)
    return dict(receipt, rules=coverage)


def execute(repo, command, links=None):
    with tempfile.TemporaryDirectory() as logs:
        env = child_environment()
        env["KIT_TEST_LOG_DIR"] = logs
        if links:
            env["KIT_TEST_IDS"] = "1"
        else:
            env.pop("KIT_TEST_IDS", None)
        started = int(time.time())
        try:
            code = subprocess.run(command, cwd=repo, env=env, stdin=subprocess.DEVNULL,
                                  stdout=2).returncode
        except OSError:
            return dict(status="unverified", reason="launch")
        if code:
            return dict(status="failed", reason="exit", exit=code)
        receipt = read_receipt(Path(logs) / "vvkit-result.json", started, int(time.time()))
        if links and receipt["status"] == "verified":
            return match_tests(Path(logs) / "vvkit-passed.json", receipt, links)
        return receipt
