"""One read-only review, one attempt, independent verification."""
import hashlib
import json
import sqlite3
import uuid
from pathlib import Path

from . import codex, opencode
from .profiles import BUILTINS, RateLimited

WORKERS = {"codex": codex, "opencode": opencode}

SOURCE = """from datetime import date, timedelta

def next_week(start):
    interval_weeks = 1
    return start + timedelta(days=interval_weeks)

print(next_week(date(2026, 1, 5)))"""
FIXTURES = {"weekly": SOURCE, "corrected": SOURCE.replace("days=", "weeks=")}
OBJECTIVE = (
    "Review the numbered Python source. The next occurrence must be one week "
    "after the start. Return only a JSON object with line (number of the faulty "
    "line, or 0 if correct) and date (the required next date as YYYY-MM-DD)."
)


def assignment(case):
    lines = FIXTURES[case].splitlines()
    return OBJECTIVE + "\n" + "\n".join(f"{i}: {line}" for i, line in enumerate(lines, 1))


def digest(case):
    return hashlib.sha256(assignment(case).encode()).hexdigest()


def connect(path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.execute("""CREATE TABLE IF NOT EXISTS reviews (
        run TEXT PRIMARY KEY, fixture TEXT, digest TEXT, profile TEXT,
        route TEXT, status TEXT, attempt TEXT UNIQUE, result TEXT)""")
    return db


def start(db, case, profile, profiles=BUILTINS):
    if case not in FIXTURES or profile not in profiles:
        raise ValueError("unknown fixture or profile")
    run = uuid.uuid4().hex
    with db:
        db.execute("INSERT INTO reviews VALUES (?, ?, ?, ?, ?, 'ready', NULL, NULL)",
                   (run, case, digest(case), profile, json.dumps(profiles[profile])))
    return run


def status(db, run):
    row = db.execute("SELECT * FROM reviews WHERE run=?", (run,)).fetchone()
    if row is None:
        raise ValueError("unknown run")
    task = dict(row, schema=1, role="reviewer")
    task["route"] = json.loads(task["route"])
    if task["result"] is not None:
        task["result"] = json.loads(task["result"])
    if task["fixture"] not in FIXTURES or task["digest"] != digest(task["fixture"]):
        task["status"] = "stale"
    return task


def transition(db, task, before, after, result=None):
    attempt = task["attempt"]
    with db:
        changed = db.execute(
            """UPDATE reviews SET status=?, attempt=?, result=?
               WHERE run=? AND status=? AND attempt IS ? AND digest=?""",
            (after, uuid.uuid4().hex if after == "running" else attempt,
             json.dumps(result) if result is not None else None,
             task["run"], before, attempt, task["digest"]))
        if changed.rowcount != 1:
            raise ValueError("stale attempt or invalid transition")
    return status(db, task["run"])


def claim(db, run, profiles=BUILTINS, allowed_model=None):
    task = status(db, run)
    if task["status"] != "ready" or task["route"] != profiles.get(task["profile"]):
        raise ValueError("run is not ready or profile changed")
    route = task["route"]
    if route["runtime"] != "fixture" and route["model"] != allowed_model:
        raise ValueError("external dispatch requires --allow-model with the exact route")
    return transition(db, task, "ready", "running")


def report(db, task, result):
    return transition(db, task, "running", "reported", result)


def cancel(db, run):
    task = status(db, run)
    if task["status"] not in ("ready", "running"):
        raise ValueError("only pending work can be cancelled")
    return transition(db, task, task["status"], "cancelled")


def dispatch(db, run, allowed_model=None, profiles=BUILTINS):
    task = claim(db, run, profiles, allowed_model)
    route = task["route"]
    if route["runtime"] == "fixture":
        # Frozen synthetic responses exercise transport and state without inference.
        result = {"line": 5 if task["fixture"] == "weekly" else 0, "date": "2026-01-12"}
    else:
        worker = WORKERS[route["runtime"]]
        try:
            result = worker.run_worker(assignment(task["fixture"]), route["model"])
        except (RuntimeError, OSError, ValueError, KeyboardInterrupt) as exc:
            failure = {"error": type(exc).__name__}
            if isinstance(exc, RateLimited):
                failure.update(status=429, retry_after_ms=exc.retry_ms)
            transition(db, task, "running", "unverified", failure)
            raise
    return report(db, task, result)


def verify(db, run):
    task = status(db, run)
    if task["status"] != "reported":
        raise ValueError("a current report is required")
    result = task["result"]
    verdict = "unverified"
    if (isinstance(result, dict) and set(result) == {"line", "date"}
            and type(result["line"]) is int and isinstance(result["date"], str)):
        expected = {"weekly": 5, "corrected": 0}
        correct = result["line"] == expected[task["fixture"]] and result["date"] == "2026-01-12"
        verdict = "verified" if correct else "failed"
    return transition(db, task, "reported", verdict, result)


def resume(db, run):
    """A fresh coordinator may grade a report, never repeat an assignment."""
    task = status(db, run)
    return verify(db, run) if task["status"] == "reported" else task
