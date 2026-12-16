"""Local development tasks pinned to immutable project memory."""
import hashlib
import json
import uuid


def document(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError("expected a regular document")
    with path.open("rb") as stream:
        data = stream.read(65537)
    text = data.decode()
    if len(data) > 65536 or b"\0" in data or not text.strip():
        raise ValueError("expected nonempty UTF-8 text up to 64 KiB")
    return text, hashlib.sha256(data).hexdigest()


def save_project(db, name, path):
    if not name.strip():
        raise ValueError("missing project name")
    context, digest = document(path)
    project = hashlib.sha256(json.dumps([name, digest]).encode()).hexdigest()
    with db:
        db.execute("""INSERT INTO projects(project, name, context) VALUES (?, ?, ?)
                      ON CONFLICT(project) DO NOTHING""", (project, name, context))
    return dict(schema=1, project=project, name=name, context_sha256=digest)


def start(db, project, objective, criteria):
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
    return dict(row, schema=1, status="active", stage=stage, next=action)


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
