"""Describe who acts next and which evidence supports a workflow decision."""
from . import profiles

MODES = ("solo", "collaborative", "orchestrated")


def execution(db, run):
    row = db.execute("SELECT mode,guidance FROM execution_modes WHERE task=?", (run,)).fetchone()
    if not row:
        return None
    policy = dict(row)
    if policy["mode"] == "solo":
        policy.update(model="inherit", delegation="disabled", review="self")
    return policy


def record_execution(db, run, mode, guidance):
    if mode is not None and mode not in MODES:
        raise ValueError("unknown execution mode")
    if guidance is not None and (not mode or guidance not in profiles.GUIDANCE):
        raise ValueError("task guidance requires an execution mode and a known guidance level")
    if mode:
        default = "minimal" if mode == "solo" else "native"
        db.execute("INSERT INTO execution_modes VALUES (?,?,?)", (run, mode, guidance or default))


def is_solo(policy):
    return bool(policy and policy["mode"] == "solo")


def assignment_guidance(policy):
    if is_solo(policy):
        raise ValueError("solo tasks run inline without worker assignments")
    return policy["guidance"] if policy else "native"


def review_guidance(policy, requested):
    if is_solo(policy) and requested and requested != policy["guidance"]:
        raise ValueError("use the pinned solo guidance level")
    return requested or (policy["guidance"] if policy else "native")


def apply_execution(task, policy):
    if not policy:
        return
    task["execution"] = policy
    action = task["next"]
    if is_solo(policy):
        if "architecture" not in task:
            task.update(next="assess", guide="applying-architecture-principles")
        elif action == "implement":
            task["guide"] = "planning-changes"
            if task["architecture"]["choice"] == "refactor-first" and "refactor" not in task:
                task.update(next="verify-refactor", guide="verifying-changes")
    elif policy["mode"] == "orchestrated" and action == "implement":
        task["next"] = "schedule"


LOCAL_ACTIONS = {
    "review": ("reviewer", "propose", "git-changes"),
    "inspect": ("coordinator", "judge", "checked-report"),
    "test": ("verifier", "check", "test-receipt"),
}


def decision(step, *, local, policy=None):
    """Derive policy from the validated state, never from a worker's proposal."""
    if step == "complete":
        proof = "test-receipt" if local else "fixture-answer"
        return dict(owner=None, kind="complete", evidence=proof)
    if step == "stop":
        return dict(owner=None, kind="stop", evidence=None)
    if step == "reconcile":
        return dict(owner="self" if is_solo(policy) else "coordinator", kind="reconcile", evidence="existing-attempt")
    if local:
        role, kind, evidence = LOCAL_ACTIONS[step]
        owner = "self" if is_solo(policy) else role
        return dict(owner=owner, kind=kind, evidence=evidence)
    evidence = {"preview": "approved-route", "restore_profile": "original-route",
                "consider_fresh": "failed-fixture"}[step]
    return dict(owner="coordinator", kind="authorize", evidence=evidence)
