"""Versioned acceptance criteria. Test names are evidence links, never commands."""
import hashlib
import json
import re

from .profiles import unique


def valid_test(value):
    return (isinstance(value, str) and 0 < len(value) <= 512
            and value == value.strip() and value.isprintable())


def parse(text):
    try:
        items = json.loads(text, object_pairs_hook=unique)
    except RecursionError as exc:
        raise ValueError("rule document too deep") from exc
    if not isinstance(items, list) or not items:
        raise ValueError("expected a nonempty array of rules")
    seen = set()
    for item in items:
        if not isinstance(item, dict) or set(item) != {"id", "version", "text", "tests"}:
            raise ValueError("expected id, version, text and tests for each rule")
        key, version, tests = item["id"], item["version"], item["tests"]
        if (not isinstance(key, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,95}", key)
                or key in seen or type(version) is not int or not 1 <= version < 2**63
                or not isinstance(item["text"], str) or not item["text"].strip()
                or not isinstance(tests, list) or not tests or not all(map(valid_test, tests))
                or len(tests) != len(set(tests))):
            raise ValueError("invalid rule or duplicate identifier")
        seen.add(key)
    return items


def bind(db, run, text):
    name = db.execute("""SELECT p.name FROM projects p JOIN tasks t ON t.project=p.project
                         WHERE t.run=?""", (run,)).fetchone()["name"]
    for rule in parse(text):
        body = json.dumps([rule["text"], sorted(rule["tests"])])
        digest = hashlib.sha256(body.encode()).hexdigest()
        latest = db.execute("""SELECT version, digest FROM rule_bindings
            WHERE project_name=? AND rule=? ORDER BY version DESC LIMIT 1""",
                            (name, rule["id"])).fetchone()
        if latest and (rule["version"] < latest["version"]
                       or (rule["version"] == latest["version"] and digest != latest["digest"])):
            raise ValueError(f"obsolete or conflicting rule version for {rule['id']}")
        db.execute("INSERT INTO rule_bindings VALUES (?, ?, ?, ?, ?)",
                   (run, name, rule["id"], rule["version"], digest))


def links(text):
    return [dict(id=r["id"], version=r["version"], tests=r["tests"]) for r in parse(text)]


def for_review(db, run):
    row = db.execute("""SELECT t.criteria FROM tasks t JOIN task_reviews tr ON tr.task=t.run
        WHERE tr.review=? AND EXISTS (SELECT 1 FROM rule_bindings WHERE task=t.run)""",
                     (run,)).fetchone()
    return links(row["criteria"]) if row else []


def coverage(links, passed):
    return [dict(id=r["id"], version=r["version"],
                 passed=[test for test in r["tests"] if test in passed],
                 missing=[test for test in r["tests"] if test not in passed]) for r in links]


def history(db, name, key):
    """Report stored outcomes only. Checking live state requires resuming a selected task."""
    rows = db.execute("""WITH attempts AS (
            SELECT task, review FROM task_reviews
            UNION ALL
            SELECT task, previous FROM review_attempts WHERE previous IS NOT NULL)
        SELECT b.task, b.version, t.project, t.criteria, t.objective,
               r.run, r.attempt, r.head, r.status, r.reason, d.verdict, d.verification
        FROM rule_bindings b JOIN tasks t ON t.run=b.task
        LEFT JOIN attempts a ON a.task=b.task
        LEFT JOIN local_reviews r ON r.run=a.review
        LEFT JOIN local_decisions d ON d.run=r.run AND d.receipt=r.receipt
        WHERE b.project_name=? AND b.rule=?
        ORDER BY b.version DESC, t.rowid DESC, r.rowid""", (name, key))
    tasks = []
    for row in rows:
        if not tasks or tasks[-1]["run"] != row["task"]:
            rule = next(item for item in parse(row["criteria"]) if item["id"] == key)
            tasks.append(dict(run=row["task"], project=row["project"], objective=row["objective"],
                              version=row["version"], text=rule["text"], tests=rule["tests"], reviews=[]))
        if row["run"]:
            verification = json.loads(row["verification"]) if row["verification"] else {}
            evidence = next((item for item in verification.get("rules", [])
                             if item["id"] == key and item["version"] == row["version"]), None)
            tasks[-1]["reviews"].append(dict(run=row["run"], attempt=row["attempt"], head=row["head"],
                                             recorded_status=row["status"], reason=row["reason"],
                                             verdict=row["verdict"], evidence=evidence))
    return dict(schema=1, scope="recorded", name=name, rule=key, tasks=tasks)
