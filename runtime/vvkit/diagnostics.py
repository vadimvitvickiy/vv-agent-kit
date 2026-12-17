"""Local workflow events committed atomically with the transitions they describe."""
import json


def install(db):
    db.execute("""CREATE TABLE IF NOT EXISTS workflow_events (
        seq INTEGER PRIMARY KEY, at TEXT DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
        task TEXT NOT NULL, event TEXT NOT NULL, step TEXT, attempt TEXT,
        review TEXT, outcome TEXT, error_type TEXT)""")
    for field in ("task", "attempt", "review"):
        db.execute(f"CREATE INDEX IF NOT EXISTS workflow_{field} ON workflow_events({field})")
    for name, operation, task, action in (
        ("start", "INSERT ON tasks", "NEW.run", "'task.started'"),
        ("mode", "INSERT ON execution_modes", "NEW.task", "'mode.' || NEW.mode"),
        ("design", "UPDATE OF design ON tasks", "NEW.run", "'design.recorded'"),
        ("plan", "UPDATE OF plan ON tasks", "NEW.run", "'plan.recorded'"),
        ("schedule", "INSERT ON schedules", "NEW.task", "'schedule.created'"),
        ("architecture", "INSERT ON architecture", "NEW.task", "'architecture.' || NEW.choice"),
    ):
        db.execute(f"""CREATE TRIGGER IF NOT EXISTS trace_{name} AFTER {operation}
            BEGIN INSERT INTO workflow_events(task,event) VALUES ({task},{action}); END""")
    for name, operation in (("claim", "INSERT"), ("transition", "UPDATE OF state")):
        db.execute(f"""CREATE TRIGGER IF NOT EXISTS trace_{name} AFTER {operation} ON assignments
            BEGIN INSERT INTO workflow_events(task,event,step,attempt,outcome)
            VALUES (NEW.task,'assignment.' || NEW.state,NEW.step,NEW.attempt,NEW.state); END""")
    for name, operation in (("review", "INSERT"), ("decision", "UPDATE OF status")):
        db.execute(f"""CREATE TRIGGER IF NOT EXISTS trace_{name} AFTER {operation} ON local_reviews
            BEGIN INSERT INTO workflow_events(task,event,attempt,review,outcome,error_type)
            SELECT task,'review.' || NEW.status,NEW.attempt,NEW.run,NEW.status,NEW.reason
            FROM task_reviews WHERE review=NEW.run; END""")


def inspect(db, reference):
    with db:
        db.execute("BEGIN")
        matches = db.execute("""SELECT run FROM tasks WHERE run=?
            UNION SELECT task FROM assignments WHERE attempt=?
            UNION SELECT task FROM task_reviews WHERE review=?
            UNION SELECT task FROM workflow_events WHERE review=? OR attempt=?""",
            (reference,) * 5).fetchall()
        if len(matches) != 1:
            raise ValueError("expected a unique task, linked review or attempt ID")
        task = matches[0][0]
        rows = db.execute("""SELECT e.*, r.head, r.findings, d.verification, d.command_digest,
            (SELECT begin_event.at FROM workflow_events begin_event
             WHERE begin_event.attempt=e.attempt AND begin_event.seq<e.seq
             AND begin_event.event IN ('assignment.claimed','review.testing')
             ORDER BY begin_event.seq LIMIT 1) AS started
            FROM workflow_events e LEFT JOIN local_reviews r ON e.review=r.run
            LEFT JOIN local_decisions d ON d.run=e.review
            WHERE e.task=? ORDER BY e.seq""", (task,))
        events = [describe(row) for row in rows]
        current = db.execute("SELECT review FROM task_reviews WHERE task=?", (task,)).fetchone()
    result = dict(schema=1, task=task, events=events, scope="recorded",
                  partial=not events or events[0]["event"] != "task.started")
    if current:
        result["current_review"] = current[0]
    return result


def describe(row):
    fields = ("seq", "at", "event", "step", "attempt", "review", "outcome", "error_type", "head")
    event = {key: row[key] for key in fields if row[key] is not None}
    state = row["outcome"]
    event["severity"] = ("error" if state == "failed" else "warning" if state in
                         ("returned", "unverified", "changes_requested", "cancelled") else "info")
    if state == "checked":
        event["findings"] = row["findings"]
    if row["started"] and state in ("submitted", "returned", "verified", "failed", "unverified"):
        event["started_at"] = row["started"]
    if state in ("verified", "failed", "unverified") and row["verification"]:
        receipt = json.loads(row["verification"])
        event["check"] = {key: receipt[key] for key in ("passed", "failed", "exit") if key in receipt}
        event["check"]["command_digest"] = row["command_digest"]
    return event


def troubleshoot(trace, reference):
    """Use the selected attempt's events, never an unrelated earlier failure."""
    events = [e for e in trace["events"] if reference in
              (trace["task"], e.get("review"), e.get("attempt"))]
    last = events[-1] if events else {}
    state = last.get("outcome")
    reason = last.get("error_type")
    if not events:
        action = "recover_evidence"
    elif state in ("testing", "claimed"):
        action = "reconcile"
    elif reason in ("coverage", "findings", "finding", "citation"):
        action = "inspect_report"
    elif reason == "drift":
        action = "compare_snapshot"
    elif state == "unverified" or reason in ("exit", "launch"):
        action = "inspect_runner"
    elif state in ("returned", "changes_requested", "failed"):
        action = "reproduce"
    else:
        action = "resume"
    owner = "coordinator" if action in ("resume", "reconcile") else "investigator"
    return dict(action=action, evidence=last.get("seq"), attempt=last.get("attempt"), owner=owner)
