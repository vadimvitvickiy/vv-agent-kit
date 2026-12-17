"""One read-only review, one attempt, independent verification."""
import hashlib
import json
import sqlite3
import uuid
from datetime import date
from pathlib import Path

from . import coordination, diagnostics, host
from .profiles import BUILTINS, RateLimited, resolve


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


HINTS = {
    "native": "",
    "minimal": "Check the units and the calendar date independently.",
    "guided": ("Check the declared interval unit against the duration expression. "
               "Derive the intended date from the requirement. Check the cited line."),
    "structured": (
        "1. Locate the start date and interval, including their units.\n"
        "2. Compare the duration unit used by the expression with the declared interval.\n"
        "3. Compute the required date independently. For example, two weeks means 14 days.\n"
        "4. Check that the cited line contains the error. If the expression is correct use 0.\n"
        "5. Check the JSON fields and date format before submitting."
    ),
}


def brief(case, route):
    hint = HINTS[route.get("guidance", "native")]
    return assignment(case) + ("\n" + hint if hint else "")


def digest(case, route):
    return hashlib.sha256(brief(case, route).encode()).hexdigest()


def connect(path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.execute("""CREATE TABLE IF NOT EXISTS reviews (
        run TEXT PRIMARY KEY, fixture TEXT, digest TEXT, profile TEXT,
        route TEXT, status TEXT, attempt TEXT UNIQUE, result TEXT)""")
    db.execute("""CREATE TABLE IF NOT EXISTS corrections (
        parent TEXT PRIMARY KEY, child TEXT UNIQUE NOT NULL, strategy TEXT NOT NULL)""")
    db.execute("""CREATE TABLE IF NOT EXISTS rate_limits (
        attempt TEXT PRIMARY KEY, retry_after_ms INTEGER)""")
    db.execute("""CREATE TABLE IF NOT EXISTS local_reviews (
        run TEXT PRIMARY KEY, repo TEXT, base TEXT, head TEXT, paths TEXT, digest TEXT,
        attempt TEXT UNIQUE, status TEXT, reason TEXT, receipt TEXT, findings INTEGER)""")
    db.execute("""CREATE TABLE IF NOT EXISTS local_criteria (
        run TEXT PRIMARY KEY, path TEXT NOT NULL, sha256 TEXT NOT NULL)""")
    db.execute("""CREATE TABLE IF NOT EXISTS local_decisions (
        run TEXT PRIMARY KEY, receipt TEXT NOT NULL, verdict TEXT NOT NULL,
        command_digest TEXT, verification TEXT)""")
    db.execute("""CREATE TABLE IF NOT EXISTS projects (
        project TEXT PRIMARY KEY, name TEXT NOT NULL, context TEXT NOT NULL)""")
    db.execute("""CREATE TABLE IF NOT EXISTS tasks (
        run TEXT PRIMARY KEY, project TEXT NOT NULL, objective TEXT NOT NULL,
        criteria TEXT NOT NULL, criteria_sha256 TEXT NOT NULL, design TEXT, plan TEXT)""")
    db.execute("""CREATE TABLE IF NOT EXISTS task_reviews (
        task TEXT PRIMARY KEY, review TEXT UNIQUE NOT NULL)""")
    db.execute("""CREATE TABLE IF NOT EXISTS rule_bindings (
        task TEXT, project_name TEXT NOT NULL, rule TEXT, version INTEGER NOT NULL,
        digest TEXT NOT NULL, PRIMARY KEY(task, rule))""")
    db.execute("""CREATE INDEX IF NOT EXISTS rule_versions
                  ON rule_bindings(project_name, rule, version)""")
    db.execute("""CREATE TABLE IF NOT EXISTS rule_checks (
        review TEXT PRIMARY KEY, criteria_sha256 TEXT NOT NULL)""")
    # Older launchers can approve aggregate counts without checking which tests ran.
    db.execute("""CREATE TRIGGER IF NOT EXISTS require_rule_check
        BEFORE UPDATE OF status ON local_reviews
        WHEN NEW.status='testing'
         AND EXISTS (SELECT 1 FROM task_reviews t JOIN rule_bindings b ON b.task=t.task
                     WHERE t.review=NEW.run)
         AND NOT EXISTS (SELECT 1 FROM rule_checks k JOIN local_criteria c ON k.review=c.run
                         WHERE k.review=NEW.run AND k.criteria_sha256=c.sha256)
        BEGIN SELECT RAISE(ABORT, 'rule checks require an updated vvkit launcher'); END""")
    db.execute("""CREATE TABLE IF NOT EXISTS schedules (
        task TEXT PRIMARY KEY, spec TEXT NOT NULL)""")
    db.execute("""CREATE TABLE IF NOT EXISTS execution_modes (
        task TEXT PRIMARY KEY, mode TEXT NOT NULL, guidance TEXT NOT NULL)""")
    # Protect Solo tasks even when an older launcher opens the same ledger.
    db.execute("""CREATE TRIGGER IF NOT EXISTS solo_no_schedule BEFORE INSERT ON schedules
        WHEN EXISTS (SELECT 1 FROM execution_modes WHERE task=NEW.task AND mode='solo')
        BEGIN SELECT RAISE(ABORT, 'solo tasks cannot schedule workers'); END""")
    db.execute("""CREATE TABLE IF NOT EXISTS assignments (
        task TEXT NOT NULL, step TEXT NOT NULL, attempt TEXT PRIMARY KEY, worker TEXT NOT NULL,
        state TEXT NOT NULL, report TEXT, digest TEXT, reason TEXT)""")
    db.execute("""CREATE TRIGGER IF NOT EXISTS solo_no_claim BEFORE INSERT ON assignments
        WHEN EXISTS (SELECT 1 FROM execution_modes WHERE task=NEW.task AND mode='solo')
        BEGIN SELECT RAISE(ABORT, 'solo tasks cannot assign workers'); END""")
    db.execute("""CREATE UNIQUE INDEX IF NOT EXISTS current_assignment
                  ON assignments(task, step) WHERE state!='returned'""")
    db.execute("""CREATE TABLE IF NOT EXISTS review_attempts (
        task TEXT NOT NULL, review TEXT PRIMARY KEY, previous TEXT UNIQUE)""")
    # Older launchers insert the current link directly, ignoring the schedule.
    db.execute("""CREATE TRIGGER IF NOT EXISTS require_schedule_check
        BEFORE INSERT ON task_reviews
        WHEN EXISTS (SELECT 1 FROM schedules WHERE task=NEW.task)
         AND NOT EXISTS (SELECT 1 FROM review_attempts
                         WHERE task=NEW.task AND review=NEW.review)
        BEGIN SELECT RAISE(ABORT, 'schedule requires an updated vvkit launcher'); END""")
    db.execute("""CREATE TABLE IF NOT EXISTS architecture (
        task TEXT PRIMARY KEY, choice TEXT NOT NULL, assessment TEXT NOT NULL)""")
    db.execute("""CREATE TABLE IF NOT EXISTS refactor_checks (
        task TEXT PRIMARY KEY, attempt TEXT UNIQUE, review TEXT NOT NULL, head TEXT NOT NULL)""")
    db.execute("""CREATE TRIGGER IF NOT EXISTS require_refactor_check
        BEFORE UPDATE OF state ON assignments WHEN NEW.state='accepted'
        AND EXISTS (SELECT 1 FROM architecture WHERE task=NEW.task AND choice='refactor-first')
        AND NOT EXISTS (SELECT 1 FROM refactor_checks WHERE task=NEW.task)
        BEGIN SELECT RAISE(ABORT, 'verify the refactor before accepting work'); END""")
    db.execute("CREATE TABLE IF NOT EXISTS edit_trials (run TEXT PRIMARY KEY, receipt TEXT NOT NULL)")
    diagnostics.install(db)
    return db


def _insert(db, run, case, fingerprint, profile, route):
    db.execute("INSERT INTO reviews VALUES (?, ?, ?, ?, ?, 'ready', NULL, NULL)",
               (run, case, fingerprint, profile, json.dumps(route)))


def start(db, case, profile, profiles=BUILTINS):
    if case not in FIXTURES:
        raise ValueError("unknown fixture")
    route = resolve(profiles, profile)
    run = uuid.uuid4().hex
    with db:
        _insert(db, run, case, digest(case, route), profile, route)
    return run


def _read(db, run):
    row = db.execute("SELECT * FROM reviews WHERE run=?", (run,)).fetchone()
    if row is None:
        raise ValueError("unknown run")
    task = dict(row, schema=1, role="reviewer")
    task["route"] = json.loads(task["route"])
    if task["result"] is not None:
        task["result"] = json.loads(task["result"])
    return task


def _eligible(task):
    result = task["result"]
    if (task["status"] != "failed" or not task["attempt"]
            or task["fixture"] not in FIXTURES
            or task["digest"] != digest(task["fixture"], task["route"])
            or not isinstance(result, dict) or set(result) != {"line", "date"}
            or type(result["line"]) is not int
            or not 0 <= result["line"] <= len(FIXTURES[task["fixture"]].splitlines())
            or not isinstance(result["date"], str)):
        return False
    try:
        return (date.fromisoformat(result["date"]).isoformat() == result["date"]
                and not _matches(task["fixture"], result))
    except ValueError:
        return False


def _fingerprint(parent, strategy):
    # The prompt stays identical. Its provenance must still distinguish the retry.
    fields = ["weekly-checker-v1", strategy, parent["run"], parent["attempt"],
              parent["digest"], parent["route"], parent["profile"], parent["result"]]
    return hashlib.sha256(json.dumps(fields, sort_keys=True).encode()).hexdigest()


def correct(db, run, strategy, profiles=BUILTINS):
    if strategy != "fresh":
        raise ValueError("only fresh retries are supported")
    with db:
        db.execute("BEGIN IMMEDIATE")
        parent = status(db, run)
        if ("parent" in parent or not _eligible(parent)
                or parent["route"] != resolve(profiles, parent["profile"])):
            raise ValueError("expected a current failed root review with an unchanged route")
        existing = db.execute("SELECT child FROM corrections WHERE parent=?", (run,)).fetchone()
        if existing:
            child = status(db, existing["child"])
            if child["status"] == "stale" or child.get("strategy") != strategy:
                raise ValueError("correction is stale or conflicting")
            return child["run"]
        # Stable ID also prevents a second child if a link is accidentally lost.
        child = uuid.uuid5(uuid.NAMESPACE_URL, "vvkit:correct:" + run).hex
        _insert(db, child, parent["fixture"], _fingerprint(parent, strategy),
                parent["profile"], parent["route"])
        db.execute("INSERT INTO corrections VALUES (?, ?, ?)", (run, child, strategy))
        return child


def status(db, run):
    task = _read(db, run)
    link = db.execute("SELECT parent, strategy FROM corrections WHERE child=?", (run,)).fetchone()
    if link:
        task.update(dict(link))
        parent = _read(db, link["parent"])
        if (link["strategy"] != "fresh" or not _eligible(parent)
                or any(task[k] != parent[k] for k in ("fixture", "profile", "route"))
                or task["digest"] != _fingerprint(parent, link["strategy"])):
            task["status"] = "stale"
    elif task["fixture"] not in FIXTURES or task["digest"] != digest(task["fixture"], task["route"]):
        task["status"] = "stale"
    return task


def transition(db, task, before, after, result=None, *, rate_limit=None):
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
        if rate_limit is not None:
            db.execute("INSERT INTO rate_limits VALUES (?, ?)", (attempt, rate_limit.retry_ms))
    return status(db, task["run"])


def preview(db, run, profiles=BUILTINS):
    task = status(db, run)
    if task["status"] != "ready" or task["route"] != resolve(profiles, task["profile"]):
        raise ValueError("run is not ready or profile changed")
    return dict(task, prompt=brief(task["fixture"], task["route"]))


def claim(db, run, profiles=BUILTINS, allowed_model=None):
    return _claim(db, run, profiles, allowed_model)[0]


def _claim(db, run, profiles, allowed_model, worker_path=None):
    task = preview(db, run, profiles)
    route = task["route"]
    if route["runtime"] != "fixture" and route["model"] != allowed_model:
        raise ValueError("external dispatch requires --allow-model with the exact route")
    host.check_route(route, worker_path)
    return transition(db, task, "ready", "running"), task["prompt"]


def report(db, task, result):
    return transition(db, task, "running", "reported", result)


def cancel(db, run):
    task = status(db, run)
    if task["status"] not in ("ready", "running"):
        raise ValueError("only pending work can be cancelled")
    return transition(db, task, task["status"], "cancelled")


def dispatch(db, run, allowed_model=None, profiles=BUILTINS, *, worker_path=None):
    task, prompt = _claim(db, run, profiles, allowed_model, worker_path)
    route = task["route"]
    if route["runtime"] == "fixture":
        # Frozen synthetic responses exercise transport and state without inference.
        result = {"line": 5 if task["fixture"] == "weekly" else 0, "date": "2026-01-12"}
    else:
        try:
            result = host.invoke(route, prompt, worker_path)
        except (RuntimeError, OSError, ValueError, RecursionError, KeyboardInterrupt) as exc:
            failure = {"error": type(exc).__name__}
            if isinstance(exc, RateLimited):
                failure.update(status=429, retry_after_ms=exc.retry_ms)
            transition(db, task, "running", "unverified", failure,
                       rate_limit=exc if isinstance(exc, RateLimited) else None)
            raise
    return report(db, task, result)


def _matches(case, result):
    return result["line"] == {"weekly": 5, "corrected": 0}[case] and result["date"] == "2026-01-12"


def verify(db, run):
    task = status(db, run)
    if task["status"] != "reported":
        raise ValueError("a current report is required")
    result = task["result"]
    verdict = "unverified"
    if (isinstance(result, dict) and set(result) == {"line", "date"}
            and type(result["line"]) is int and isinstance(result["date"], str)):
        verdict = "verified" if _matches(task["fixture"], result) else "failed"
    return transition(db, task, "reported", verdict, result)


def resume(db, run):
    """A fresh coordinator may grade a report, never repeat an assignment."""
    task = status(db, run)
    return verify(db, run) if task["status"] == "reported" else task


def coordinate(db, run, profiles=BUILTINS):
    """Resolve a review family and grade a pending report without launching a worker."""
    with db:
        # Serialize the child lookup and grade with correction creation and other hosts.
        db.execute("BEGIN IMMEDIATE")
        task = status(db, run)
        root = task.get("parent", run)
        if root == run:
            link = db.execute("SELECT child FROM corrections WHERE parent=?", (root,)).fetchone()
            if link:
                task = status(db, link["child"])
        if task["status"] == "reported":
            task = verify(db, task["run"])

    state = task["status"]
    action = "stop"
    if state == "ready" or (state == "failed" and root == task["run"] and _eligible(task)):
        name = task["profile"]
        if name not in profiles or resolve(profiles, name) != task["route"]:
            action = "restore_profile"
        else:
            action = "preview" if state == "ready" else "consider_fresh"
    elif state == "running":
        action = "reconcile"
    elif state == "verified":
        action = "complete"

    # This record can enter another host's context. Never forward a worker message.
    summary = {k: task[k] for k in ("schema", "run", "role", "fixture", "profile",
                                    "route", "status", "attempt", "digest")}
    summary.update(root=root, next=action, decision=coordination.decision(action, local=False))
    if state == "unverified":
        # A malformed model answer may itself contain a status or retry delay.
        limit = db.execute("SELECT retry_after_ms FROM rate_limits WHERE attempt=?",
                           (task["attempt"],)).fetchone()
        if limit:
            summary["provider_status"] = 429
            if limit["retry_after_ms"] is not None:
                summary["retry_after_ms"] = limit["retry_after_ms"]
    return summary
