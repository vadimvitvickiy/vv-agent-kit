"""Local development tasks pinned to immutable project memory."""
import hashlib
import json
import os
import tempfile
import uuid

from . import profiles, rules

DOCUMENTS = ("context", "criteria", "design", "plan")
MODES = ("solo", "collaborative", "orchestrated")


def execution(db, run):
    row = db.execute("SELECT mode,guidance FROM execution_modes WHERE task=?", (run,)).fetchone()
    if not row:
        return None
    policy = dict(row)
    if policy["mode"] == "solo":
        policy.update(model="inherit", delegation="disabled", review="self")
    return policy


def document(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError("expected a regular document")
    with path.open("rb") as stream:
        data = stream.read(65537)
    text = data.decode()
    if len(data) > 65536 or b"\0" in data or not text.strip():
        raise ValueError("expected nonempty UTF-8 text up to 64 KiB")
    return text, hashlib.sha256(data).hexdigest()


def project_id(name, digest):
    return hashlib.sha256(json.dumps([name, digest]).encode()).hexdigest()


def save_project(db, name, path):
    if not name.strip():
        raise ValueError("missing project name")
    context, digest = document(path)
    project = project_id(name, digest)
    with db:
        db.execute("""INSERT INTO projects(project, name, context) VALUES (?, ?, ?)
                      ON CONFLICT(project) DO NOTHING""", (project, name, context))
    return dict(schema=1, project=project, name=name, context_sha256=digest)


def project_context(db, project):
    row = db.execute("SELECT * FROM projects WHERE project=?", (project,)).fetchone()
    if row is None:
        raise ValueError("unknown project snapshot")
    digest = hashlib.sha256(row["context"].encode()).hexdigest()
    if project_id(row["name"], digest) != project:
        raise ValueError("saved project context digest mismatch")
    return dict(row, schema=1, context_sha256=digest)


def projects(db, name=None):
    """Inventory a consistent ledger snapshot without opening project files or checking Git."""
    snapshots = {}
    entries = {}
    with db:
        db.execute("BEGIN")
        for row in db.execute("""SELECT p.project, p.name, t.run, t.objective,
                CASE WHEN t.plan IS NOT NULL THEN 'plan'
                     WHEN t.design IS NOT NULL THEN 'design' ELSE 'requirements' END AS document,
                s.task IS NOT NULL AS scheduled, tr.review, r.status AS recorded_review_status
                FROM projects p LEFT JOIN tasks t ON t.project=p.project
                LEFT JOIN schedules s ON s.task=t.run
                LEFT JOIN task_reviews tr ON tr.task=t.run
                LEFT JOIN local_reviews r ON r.run=tr.review
                WHERE ? IS NULL OR p.name=? ORDER BY p.rowid DESC, t.rowid DESC""", (name, name)):
            project = snapshots.setdefault(row["project"], dict(project=row["project"],
                                                                name=row["name"], tasks=[]))
            if row["run"] is None:
                continue
            task = dict(run=row["run"], objective=row["objective"], last_document=row["document"],
                        scheduled=bool(row["scheduled"]), open_attempts=[], superseded_rules=[],
                        review=row["review"], recorded_review_status=row["recorded_review_status"])
            entries[row["run"]] = task
            project["tasks"].append(task)
        for row in db.execute("""SELECT task, step, attempt, state FROM assignments
                                 WHERE state IN ('claimed', 'submitted') ORDER BY rowid"""):
            if row["task"] in entries:
                entries[row["task"]]["open_attempts"].append(
                    dict(step=row["step"], attempt=row["attempt"], state=row["state"]))
        for row in db.execute("""WITH versions AS (
                SELECT project_name, rule, MAX(version) AS latest FROM rule_bindings
                WHERE ? IS NULL OR project_name=? GROUP BY project_name, rule)
                SELECT b.task, b.rule, b.version, v.latest FROM rule_bindings b
                JOIN versions v USING (project_name, rule) WHERE b.version<v.latest
                ORDER BY b.rule""", (name, name)):
            entries[row["task"]]["superseded_rules"].append(
                dict(id=row["rule"], version=row["version"], latest=row["latest"]))
    return dict(schema=1, scope="recorded", projects=list(snapshots.values()))


def start(db, project, objective, criteria, *, versioned=False, mode=None, guidance=None):
    if mode is not None and mode not in MODES:
        raise ValueError("unknown execution mode")
    if guidance is not None and (not mode or guidance not in profiles.GUIDANCE):
        raise ValueError("task guidance requires an execution mode and a known guidance level")
    if not objective.strip():
        raise ValueError("missing task objective")
    text, digest = document(criteria)
    run = "task-" + uuid.uuid4().hex
    with db:
        created = db.execute("""INSERT INTO tasks(run, project, objective, criteria, criteria_sha256)
            SELECT ?, project, ?, ?, ? FROM projects WHERE project=?""",
            (run, objective, text, digest, project))
        if not created.rowcount:
            raise ValueError("unknown project snapshot")
        if mode:
            default = "minimal" if mode == "solo" else "native"
            db.execute("INSERT INTO execution_modes VALUES (?,?,?)", (run, mode, guidance or default))
        if versioned:
            rules.bind(db, run, text)
    return status(db, run)


def inventory(db):
    rows = db.execute("""SELECT t.run, p.name, t.objective, r.review
        FROM tasks t JOIN projects p ON t.project=p.project
        LEFT JOIN task_reviews r ON t.run=r.task ORDER BY t.rowid DESC""")
    return dict(schema=1, tasks=[dict(row) for row in rows])


def assess(db, run, assessment):
    fields = {"choice", "boundary", "rationale", "regression", "observability"}
    if (not isinstance(assessment, dict) or set(assessment) != fields
            or any(not isinstance(v, str) or not v.strip() for v in assessment.values())
            or assessment["choice"] not in ("extend", "refactor-first", "defer")):
        raise ValueError("expected an architecture choice, boundary, rationale, regression and observability")
    with db:
        db.execute("BEGIN IMMEDIATE")
        task = status(db, run)
        if task.get("architecture") == assessment:
            return task
        if "architecture" in task or task["next"] not in ("assess", "design"):
            raise ValueError("record the architecture decision once before design")
        db.execute("INSERT INTO architecture VALUES (?,?,?)",
                   (run, assessment["choice"], json.dumps(assessment)))
        return status(db, run)


def status(db, run):
    row = db.execute("""SELECT t.*, p.name, p.context FROM tasks t
                        JOIN projects p ON t.project=p.project WHERE t.run=?""", (run,)).fetchone()
    if row is None:
        raise ValueError("unknown task")
    if row["design"] is None:
        stage, action = "requirements", "design"
    elif row["plan"] is None:
        stage, action = "design", "plan"
    else:
        stage, action = "plan", "implement"
    guide = {"design": "designing-changes", "plan": "planning-changes",
             "implement": "delegating-work"}[action]
    task = dict(row, schema=1, status="active", stage=stage, next=action, guide=guide)
    policy = execution(db, run)
    if policy:
        task["execution"] = policy
    assessment = db.execute("SELECT assessment FROM architecture WHERE task=?", (run,)).fetchone()
    if assessment:
        task["architecture"] = json.loads(assessment[0])
    prerequisite = db.execute("SELECT review,head,attempt FROM refactor_checks WHERE task=?", (run,)).fetchone()
    if prerequisite:
        task["refactor"] = dict(prerequisite)
    if policy and policy["mode"] == "solo":
        if not assessment:
            task.update(next="assess", guide="applying-architecture-principles")
        elif action == "implement":
            task["guide"] = "planning-changes"
            if task["architecture"]["choice"] == "refactor-first" and not prerequisite:
                task.update(next="verify-refactor", guide="verifying-changes")
    elif policy and policy["mode"] == "orchestrated" and action == "implement":
        task["next"] = "schedule"
    if db.execute("SELECT 1 FROM rule_bindings WHERE task=?", (run,)).fetchone():
        task["rules"] = rules.links(row["criteria"])
    return task


def export(db, run, name, destination):
    task = status(db, run)
    if name not in DOCUMENTS or task[name] is None:
        raise ValueError("requested task document is unavailable")
    data = task[name].encode()
    digest = hashlib.sha256(data).hexdigest()
    if name == "criteria" and digest != task["criteria_sha256"]:
        raise ValueError("saved criteria digest mismatch")
    if name == "context" and project_id(task["name"], digest) != task["project"]:
        raise ValueError("saved project context digest mismatch")
    # Publish only a complete private file. A hard link fails if any entry,
    # including a dangling symlink, already occupies the destination.
    with tempfile.NamedTemporaryFile(dir=destination.parent) as staged:
        staged.write(data)
        staged.flush()
        os.link(staged.name, destination)
    return dict(schema=1, run=run, document=name, sha256=digest, bytes=len(data))


def record(db, run, stage, path):
    text, _ = document(path)
    with db:
        db.execute("BEGIN IMMEDIATE")
        task = status(db, run)
        if stage not in ("design", "plan"):
            raise ValueError("unknown task stage")
        if task[stage] == text:
            return task
        if task["next"] != stage:
            raise ValueError("cannot skip a stage or replace a recorded document")
        db.execute(f"UPDATE tasks SET {stage}=? WHERE run=?", (text, run))
        return status(db, run)
