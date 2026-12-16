"""Run an explicitly supplied local check and inspect its private test receipt."""
import json
import os
import subprocess
import tempfile
import time
from pathlib import Path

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


def execute(repo, command):
    with tempfile.TemporaryDirectory() as logs:
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        env["KIT_TEST_LOG_DIR"] = logs
        started = int(time.time())
        try:
            code = subprocess.run(command, cwd=repo, env=env, stdin=subprocess.DEVNULL,
                                  stdout=2).returncode
        except OSError:
            return dict(status="unverified", reason="launch")
        if code:
            return dict(status="failed", reason="exit", exit=code)
        return read_receipt(Path(logs) / "vvkit-result.json", started, int(time.time()))
