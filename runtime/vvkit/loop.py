"""Bounded local exercise. All effects are disposable or part of one SQLite transaction."""
import asyncio
import hashlib
import json
import uuid

from . import delivery, host, profiles

PROTOCOL = "delivery-v1"
TERMINAL = ("complete", "escalate", "reconcile")
PROMPT = (
    "Synthetic queue. Operation A commits but loses its acknowledgement and retries. "
    "Operation B has the same payload and must also commit. Choose a deduplication key "
    "to commit each operation exactly once. Return only JSON with field key set to "
    "operation_id or payload. Use no tools."
)


def install(db):
    db.execute("""CREATE TABLE IF NOT EXISTS loop_runs (
        run TEXT PRIMARY KEY, protocol TEXT NOT NULL, budget INTEGER NOT NULL)""")
    db.execute("""CREATE TABLE IF NOT EXISTS loop_steps (
        run TEXT, seq INTEGER, receipt TEXT NOT NULL, PRIMARY KEY(run,seq))""")


def start(db, budget):
    if not 1 <= budget <= 20:
        raise ValueError("choose a handoff budget from 1 to 20")
    run = "loop-" + uuid.uuid4().hex
    with db:
        db.execute("INSERT INTO loop_runs VALUES (?,?,?)", (run, PROTOCOL, budget))
    return status(db, run)


def fingerprint(config):
    return hashlib.sha256(json.dumps([PROTOCOL, config], sort_keys=True).encode()).hexdigest()


def status(db, run):
    row = db.execute("SELECT * FROM loop_runs WHERE run=?", (run,)).fetchone()
    if not row or row["protocol"] != PROTOCOL:
        raise ValueError("unknown run or changed exercise protocol")
    steps = []
    for item in db.execute("SELECT seq,receipt FROM loop_steps WHERE run=? ORDER BY seq", (run,)):
        receipt = json.loads(item["receipt"])
        digest = receipt.pop("digest")
        previous = steps[-1]["digest"] if steps else run
        if item["seq"] != len(steps) + 1 or fingerprint([previous, receipt]) != digest:
            raise ValueError("stale exercise evidence")
        steps.append(dict(receipt, digest=digest))
    return dict(schema=1, run=run, budget=row["budget"], steps=steps,
                next=steps[-1]["next"] if steps else "verify")


def handoff(state):
    steps = state["steps"]
    previous = steps[-1] if steps else {}
    config = previous.get("config", dict(instrumented=False, deduplicate=None)).copy()
    role = state["next"]
    receipt = dict(role=role, config=config, attempt=uuid.uuid4().hex,
                   parent=previous.get("attempt"), input_digest=fingerprint(config))
    if role == "verify":
        evidence = asyncio.run(delivery.exercise(**config))
        passed = delivery.verify(evidence)
        receipt.update(evidence=evidence, next="complete" if passed else "investigate")
    elif role == "investigate":
        if previous["input_digest"] != fingerprint(config):
            raise ValueError("stale verification evidence")
        cause = delivery.diagnosis(previous["evidence"])
        action = {"missing_trace": "instrument", "duplicate_after_ack_loss": "repair"}.get(cause)
        receipt.update(reason=cause, next=action or "escalate")
    elif role in ("instrument", "repair"):
        if role == "instrument":
            config["instrumented"] = True
        else:
            config["deduplicate"] = "operation_id"
        receipt.update(next="verify")
        if fingerprint(config) == receipt["input_digest"]:
            receipt.update(next="escalate", reason="no_progress")
    else:
        raise ValueError("unknown exercise role")
    if len(steps)+1 >= state["budget"] and receipt["next"] not in TERMINAL:
        receipt.update(next="escalate", reason="budget")
    return receipt


def append(db, state, receipt):
    previous = state["steps"][-1]["digest"] if state["steps"] else state["run"]
    receipt["digest"] = fingerprint([previous, receipt])
    db.execute("INSERT INTO loop_steps VALUES (?,?,?)",
               (state["run"], len(state["steps"])+1, json.dumps(receipt)))


def propose(db, run, route, reservation):
    # A missing reply leaves the committed reservation for reconciliation.
    try:
        answer = host.invoke(route, PROMPT, None)
    except (RuntimeError, ValueError, OSError):
        raise RuntimeError("proposal unavailable, resume to reconcile without redispatch") from None
    with db:
        db.execute("BEGIN IMMEDIATE")
        state = status(db, run)
        if state["steps"][-1]["digest"] != reservation["digest"]:
            raise ValueError("proposal no longer matches the reserved attempt")
        valid = answer in ({"key": "operation_id"}, {"key": "payload"})
        receipt = dict(role="repair", attempt=uuid.uuid4().hex, parent=reservation["attempt"],
                       config=reservation["config"].copy(), input_digest=reservation["input_digest"],
                       requested_model=route["model"], next="verify")
        if valid:
            receipt["config"]["deduplicate"] = answer["key"]
        else:
            receipt.update(next="escalate", reason="invalid_proposal")
        append(db, state, receipt)


def advance(db, run, once=False, allow_model=None):
    while True:
        with db:
            db.execute("BEGIN IMMEDIATE")
            state = status(db, run)
            if state["next"] in TERMINAL:
                return state
            if state["next"] == "repair" and allow_model:
                routes = {profiles.HARNESS_MODEL: "harness", profiles.DIRECT_MODEL: "deepseek"}
                if allow_model not in routes:
                    raise ValueError("unsupported repair route")
                if len(state["steps"]) + 3 > state["budget"]:
                    raise ValueError("insufficient budget for reservation, repair and verification")
                route = dict(runtime=routes[allow_model], model=allow_model)
                host.check_route(route, None)
                previous = state["steps"][-1]
                reservation = dict(role="reserve", next="reconcile", attempt=uuid.uuid4().hex,
                                   parent=previous["attempt"], config=previous["config"],
                                   input_digest=fingerprint(previous["config"]),
                                   requested_model=allow_model, prompt_digest=fingerprint(PROMPT))
                append(db, state, reservation)
            else:
                receipt = handoff(state)
                append(db, state, receipt)
                if once or receipt["next"] in TERMINAL:
                    return status(db, run)
                continue
        propose(db, run, route, reservation)
        if once:
            return status(db, run)
        allow_model = None
