"""Local work assignments. Only the host can launch or stop a worker."""
from graphlib import CycleError, TopologicalSorter
import hashlib
import json
import re
import uuid

from . import coordination, guides, profiles, tasks


CODING_RULES = (
    "Apply decomposition, modularisation, SOLID, DRY and YAGNI. Keep responsibilities cohesive, "
    "preserve caller contracts, give each business rule one owner and avoid speculative layers. "
    "Trace changed operations across retries with safe identifiers and error categories. "
    "Check redaction and correlation on success and failure."
)


def label(value):
    if not isinstance(value, str) or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._-]{0,95}", value):
        raise ValueError("expected a short name using letters, digits, dot, underscore or dash")
    return value


def read_json(path):
    try:
        return json.loads(tasks.document(path)[0], object_pairs_hook=profiles.unique)
    except RecursionError as exc:
        raise ValueError("assignment configuration too deep") from exc


def settings(config, routes, default_guidance="native"):
    profile = label(config.get("profile"))
    if profile == "local" and profile in routes:
        raise ValueError("use a distinct profile name for a configured route")
    route = {} if profile == "local" else profiles.resolve(routes, profile)
    if route.get("runtime") == "fixture":
        raise ValueError("fixture profiles cannot implement development tasks")
    guidance = config.get("guidance", route.get("guidance", default_guidance))
    if guidance not in profiles.GUIDANCE:
        raise ValueError("unknown guidance level")
    result = dict(profile=profile, guidance=guidance)
    if route:
        result["requested"] = dict(runtime=route["runtime"], model=route["model"])
    if "guide" in config:
        name = label(config["guide"])
        result.update(guide=name, guide_sha256=guides.read(name)["sha256"])
    return result


def role_map(path, routes, default_guidance):
    roles = read_json(path)
    if not isinstance(roles, dict) or not roles:
        raise ValueError("expected an object mapping roles to local settings")
    result = {}
    for role, config in roles.items():
        if not isinstance(config, dict) or config.keys() - {"profile", "guidance", "guide"}:
            raise ValueError("unexpected role settings")
        result[label(role)] = settings(config, routes, default_guidance)
    return result


def parse(path, routes, roles_path, default_guidance="native"):
    roles = role_map(roles_path, routes, default_guidance) if roles_path else None
    steps = read_json(path)
    if not isinstance(steps, list) or not steps:
        raise ValueError("expected a nonempty array of assignments")
    graph = {}
    for step in steps:
        if (not isinstance(step, dict) or set(step) - {"id", "role", "objective", "profile",
                                                       "guidance", "after"}):
            raise ValueError("unexpected assignment fields")
        key = label(step.get("id"))
        role = label(step.get("role"))
        if roles is None:
            step.setdefault("profile", "local")
            step.update(settings(step, routes, default_guidance))
        else:
            if role not in roles or "profile" in step or "guidance" in step:
                raise ValueError("configure every role only in --roles")
            step.update(roles[role])
        after = step.setdefault("after", [])
        if (key in graph or not isinstance(step.get("objective"), str)
                or not step["objective"].strip() or not isinstance(after, list)
                or len({label(item) for item in after}) != len(after)):
            raise ValueError("invalid or duplicate assignment")
        graph[key] = after
    if any(dep not in graph for after in graph.values() for dep in after):
        raise ValueError("unknown dependency")
    try:
        TopologicalSorter(graph).prepare()
    except CycleError as exc:
        raise ValueError("cyclic assignments") from exc
    return steps


def assignment_hints(step, *, legacy=False):
    # Old schedules derived hints at read time. Preserve their input digests.
    detail = ("Identify affected files, implement the smallest in-scope change, run the relevant "
              "authorized checks and report changed paths, results and remaining risks." if legacy else
              "Respect the assigned scope. Report evidence, remaining risks and any blockers.")
    hints = [
        "Check the acceptance criteria before reporting.",
        "Check prerequisite outputs and preserve unrelated edits. Explain incomplete work.",
        detail,
    ]
    return hints[:profiles.GUIDANCE.index(step["guidance"])]


def schedule(db, run, path, routes, roles_path=None):
    guidance = coordination.assignment_guidance(coordination.execution(db, run))
    steps = parse(path, routes, roles_path, guidance)
    with db:
        db.execute("BEGIN IMMEDIATE")
        task = tasks.status(db, run)
        if task.get("architecture", {}).get("choice") == "refactor-first":
            roots = [s for s in steps if not s["after"]]
            if len(roots) != 1 or roots[0]["role"] != "refactor":
                raise ValueError("start with one refactor role and depend on it")
        if task["next"] not in ("implement", "schedule") or db.execute(
                "SELECT 1 FROM task_reviews WHERE task=?", (run,)).fetchone():
            raise ValueError("schedule a planned task before starting review")
        existing = db.execute("SELECT spec FROM schedules WHERE task=?", (run,)).fetchone()
        if existing:
            pinned = json.loads(existing["spec"])
            for step in pinned:
                step.pop("coding_rules", None)
                step.pop("contract", None)
                step.pop("hints", None)
            if pinned != steps:
                raise ValueError("cannot replace an existing schedule")
        else:
            contracts = guides.roles()
            for step in steps:
                if step["role"] in contracts:
                    step["contract"] = contracts[step["role"]]
                step["coding_rules"] = CODING_RULES
                step["hints"] = assignment_hints(step)
            db.execute("INSERT INTO schedules VALUES (?, ?)", (run, json.dumps(steps)))


def progress(db, task):
    rows = db.execute("""SELECT s.spec, a.step, a.attempt, a.worker, a.state, a.digest
        FROM schedules s LEFT JOIN assignments a ON s.task=a.task
        WHERE s.task=? ORDER BY a.rowid""", (task["run"],)).fetchall()
    if not rows:
        return task
    assignments = {}
    returned = {}
    for row in rows:
        if row["state"] == "returned":
            returned.setdefault(row["step"], []).append(row["attempt"])
        elif row["step"]:
            assignments[row["step"]] = row
    steps = json.loads(rows[0]["spec"])
    accepted = {k for k, r in assignments.items() if r["state"] == "accepted"}
    busy = len(accepted) != len(assignments)
    ready = []
    for step in steps:
        key = step["id"]
        step["returned"] = returned.get(key, [])
        if key in assignments:
            row = assignments[key]
            step.update({field: row[field] for field in ("attempt", "worker", "state", "digest")})
        elif not busy and accepted.issuperset(step["after"]):
            step["state"] = "ready"
            ready.append(key)
        else:
            step["state"] = "blocked"
    if any(r["state"] == "submitted" for r in assignments.values()):
        action = "inspect"
    elif ready:
        action = "claim"
    elif len(accepted) == len(steps):
        action = "local-start"
    else:
        action = "reconcile"
    kind = {"claim": "assign", "inspect": "judge", "local-start": "check",
            "reconcile": "reconcile"}[action]
    decision = dict(owner="coordinator", kind=kind, evidence="assignment-ledger")
    guide = "reflecting-on-changes" if action == "local-start" else "delegating-work"
    return dict(task, stage="implementation", next=action, ready=ready, steps=steps,
                guide=guide, decision=decision)


def require_open_schedule(db, run):
    # A legacy ledger may already have linked a review before the last acceptance.
    if db.execute("SELECT 1 FROM task_reviews WHERE task=?", (run,)).fetchone():
        raise ValueError("review already linked, cannot change assignments")


def claim(db, run, step, worker):
    with db:
        db.execute("BEGIN IMMEDIATE")
        require_open_schedule(db, run)
        task = progress(db, tasks.status(db, run))
        if step not in task.get("ready", []):
            raise ValueError("step unavailable, resume the task")
        attempt = uuid.uuid4().hex
        db.execute("""INSERT INTO assignments(task, step, worker, attempt, state)
                      VALUES (?, ?, ?, ?, 'claimed')""", (run, step, label(worker), attempt))
        return brief(db, run, attempt)


def brief(db, run, attempt):
    row = db.execute("""SELECT a.*, s.spec FROM assignments a JOIN schedules s ON s.task=a.task
                        WHERE a.task=? AND a.attempt=?""", (run, attempt)).fetchone()
    if not row:
        raise ValueError("unknown assignment")
    task = tasks.status(db, run)
    step = next(s for s in json.loads(row["spec"]) if s["id"] == row["step"])
    inputs = {r["step"]: r["report"] for r in db.execute(
        "SELECT step, report FROM assignments WHERE task=? AND state='accepted'", (run,))
        if r["step"] in step["after"]}
    previous = db.execute("""SELECT attempt, reason FROM assignments
        WHERE task=? AND step=? AND state='returned' AND rowid < (
            SELECT rowid FROM assignments WHERE attempt=?)
        ORDER BY rowid DESC LIMIT 1""", (run, row["step"], attempt)).fetchone()
    if "hints" not in step:
        step["hints"] = assignment_hints(step, legacy=True)
    payload = dict(step, schema=1, run=run, attempt=attempt, worker=row["worker"],
                   inputs=inputs, previous=dict(previous) if previous else None,
                   project=task["project"], context=task["context"], design=task["design"],
                   plan=task["plan"], boundary="local-only", task_objective=task["objective"],
                   criteria=task["criteria"])
    for field in ("rules", "architecture"):
        if field in task:
            payload[field] = task[field]
    if "execution" in task:
        payload["execution"] = task["execution"]
    if "refactor" in task and step["after"]:
        payload["refactor"] = task["refactor"]
    digest = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()
    return dict(payload, input_sha256=digest, state=row["state"], report=row["report"],
                digest=row["digest"], reason=row["reason"])


def guide(db, run, attempt):
    assignment = brief(db, run, attempt)
    if "guide" not in assignment:
        raise ValueError("no portable guide selected for this assignment")
    document = guides.read(assignment["guide"])
    if document["sha256"] != assignment["guide_sha256"]:
        raise ValueError("guide changed, use the launcher that scheduled this assignment")
    return document


def transition(db, run, attempt, action, path=None, expected=None, *, verify_refactor=None):
    text, digest = tasks.document(path) if path else (None, None)
    with db:
        db.execute("BEGIN IMMEDIATE")
        require_open_schedule(db, run)
        current = brief(db, run, attempt)
        state = current["state"]
        if action == "submit" and state == "claimed":
            if expected != current["input_sha256"]:
                raise ValueError("report does not match the assignment brief")
            db.execute("UPDATE assignments SET state='submitted', report=?, digest=? WHERE attempt=?",
                       (text, digest, attempt))
        elif action == "accept" and state == "submitted":
            if expected != current["digest"]:
                raise ValueError("inspect the submitted report before accepting its digest")
            architecture = current.get("architecture", {})
            if architecture.get("choice") == "refactor-first" and not current["after"]:
                if verify_refactor is None:
                    raise ValueError("supply a verified --refactor-review")
                verify_refactor(db, run, attempt, architecture["regression"])
            elif verify_refactor is not None:
                raise ValueError("unexpected prerequisite review")
            db.execute("UPDATE assignments SET state='accepted' WHERE attempt=?", (attempt,))
        elif action == "return" and state in ("claimed", "submitted"):
            if expected != current["digest"]:
                raise ValueError("assignment changed, inspect the existing attempt")
            db.execute("UPDATE assignments SET state='returned', reason=? WHERE attempt=?",
                       (text, attempt))
        else:
            raise ValueError("assignment changed, inspect the existing attempt")
