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
