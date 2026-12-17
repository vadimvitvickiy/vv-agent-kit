"""Versioned acceptance criteria. Test names are evidence links, never commands."""
import hashlib
import json
import re

from .profiles import unique


def valid_test(value):
    return (isinstance(value, str) and 0 < len(value) <= 512
            and value == value.strip() and value.isprintable())


def valid_path(value):
    return (isinstance(value, str) and value.isprintable() and "\\" not in value
            and not re.match(r"[A-Za-z]:", value)
            and all(part not in ("", ".", "..") for part in value.split("/")))


def parse(text):
    try:
        items = json.loads(text, object_pairs_hook=unique)
    except RecursionError as exc:
        raise ValueError("rule document too deep") from exc
    if not isinstance(items, list) or not items:
        raise ValueError("expected a nonempty array of rules")
    seen = set()
    for item in items:
        if not isinstance(item, dict) or item.keys() - {"paths"} != {"id", "version", "text", "tests"}:
            raise ValueError("expected id, version, text, tests and optional paths for each rule")
        paths = item.get("paths", [])
        if (not isinstance(paths, list) or not all(map(valid_path, paths))
                or len(paths) != len(set(paths))):
            raise ValueError("expected distinct repository-relative paths")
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
        # A file move changes the task snapshot without changing the rule's meaning.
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
    return [{key: value for key, value in rule.items() if key != "text"} for rule in parse(text)]


def for_review(db, run, paths):
    row = db.execute("""SELECT t.criteria FROM tasks t JOIN task_reviews tr ON tr.task=t.run
        WHERE tr.review=? AND EXISTS (SELECT 1 FROM rule_bindings WHERE task=t.run)""",
                     (run,)).fetchone()
    selected = links(row["criteria"]) if row else []
    changed = set(paths)
    for rule in selected:
        if "paths" in rule:
            rule["changed_paths"] = [p for p in rule["paths"] if p in changed]
    return selected


def coverage(links, passed):
    return [dict(id=r["id"], version=r["version"],
                 passed=[test for test in r["tests"] if test in passed],
                 missing=[test for test in r["tests"] if test not in passed]) for r in links]


def impact(db, name, scope):
    """Find exact path links without turning the inventory into a test selection policy."""
    changed = {path for layer in ("committed", "staged", "unstaged", "untracked")
               for path in scope[layer]}
    rows = db.execute("""SELECT t.run, t.criteria FROM tasks t
        JOIN (SELECT DISTINCT task FROM rule_bindings WHERE project_name=?) b ON b.task=t.run
        ORDER BY t.rowid DESC""", (name,))
    candidates, historical, unlinked = [], [], []
    unmatched = changed.copy()
    seen = {}
    for row in rows:
        for rule in links(row["criteria"]):
            key = rule["id"]
            paths = rule.get("paths", [])
            latest = key not in seen
            # A path can move without a version bump. Keep the newest occurrence
            # of each rule/path pair and separate links absent from the latest task.
            previous = seen.setdefault(key, set())
            matches = sorted(changed.intersection(paths) - previous)
            previous.update(matches)
            if latest and not paths:
                unlinked.append(key)
            if not matches:
                continue
            entry = dict(id=key, version=rule["version"], run=row["run"], paths=matches)
            if latest:
                candidates.append(dict(entry, tests=rule["tests"]))
                unmatched.difference_update(matches)
            else:
                historical.append(entry)
    return dict(schema=1, name=name, scope=scope, candidates=candidates, historical=historical,
                unmatched_paths=sorted(unmatched), rules_without_paths=sorted(unlinked))


def history(db, name, key):
    """Report stored outcomes only. Checking live state requires resuming a selected task."""
    rows = db.execute("""WITH attempts AS (
            SELECT task, review FROM task_reviews
            UNION ALL
            SELECT task, previous FROM review_attempts WHERE previous IS NOT NULL)
        SELECT b.task, b.version, t.project, t.criteria, t.objective,
               r.run, r.attempt, r.head, r.paths, r.status, r.reason, d.verdict, d.verification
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
                              version=row["version"], text=rule["text"], tests=rule["tests"],
                              paths=rule.get("paths", []), reviews=[]))
        if row["run"]:
            verification = json.loads(row["verification"]) if row["verification"] else {}
            evidence = next((item for item in verification.get("rules", [])
                             if item["id"] == key and item["version"] == row["version"]), None)
            changed = set(json.loads(row["paths"]))
            tasks[-1]["reviews"].append(dict(
                run=row["run"], attempt=row["attempt"], head=row["head"],
                recorded_status=row["status"], reason=row["reason"],
                changed_paths=[p for p in tasks[-1]["paths"] if p in changed],
                verdict=row["verdict"], evidence=evidence))
    return dict(schema=1, scope="recorded", name=name, rule=key, tasks=tasks)
