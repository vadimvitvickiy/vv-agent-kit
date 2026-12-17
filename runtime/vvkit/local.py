"""Read-only local diff review. Only scope and evidence receipts enter SQLite."""
import hashlib
import json
import os
import re
import subprocess
import uuid
from itertools import islice
from pathlib import Path

from . import checks, coordination, rules, tasks, work
from .host import child_environment
from .profiles import unique


def git(repo, *args):
    # Ignore inherited repository and index overrides from the invoking host.
    env = child_environment()
    env["GIT_NO_LAZY_FETCH"] = "1"
    try:
        return subprocess.check_output(
            ["git", "--no-optional-locks", "--literal-pathspecs", "-c", "core.fsmonitor=false",
             *args], cwd=repo, env=env, stderr=subprocess.DEVNULL)
    except (OSError, subprocess.CalledProcessError) as exc:
        raise ValueError("cannot read local review scope") from exc


def revision(repo, name):
    return git(repo, "rev-parse", "--verify", "--end-of-options",
               name + "^{commit}").decode().strip()


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def snapshot(repo, base, criteria_sha256=None):
    head = revision(repo, "HEAD")
    target = ("--cached", head) if base is None else (base, head)
    diff = ("diff", "--no-ext-diff", "--no-textconv", "--no-renames", "--no-color",
            "--ignore-submodules=none", *target)
    raw = git(repo, *diff, "--raw", "--no-abbrev", "-z", "--")
    fields = raw.split(b"\0")[:-1]
    if len(fields) % 2:
        raise ValueError("incomplete Git diff")
    blobs = {}
    for metadata, path in zip(fields[::2], fields[1::2]):
        before, after, old, new, kind = metadata.split()
        if (kind not in (b"A", b"D", b"M") or b"160000" in (before[1:], after)
                or path in blobs):
            raise ValueError("unsupported or ambiguous change requires manual inspection")
        blobs[path] = (old.decode(), new.decode())
    identity = ["local-v1", repo, base, head, hashlib.sha256(raw).hexdigest()]
    if criteria_sha256 is not None:
        identity.append(criteria_sha256)
    return head, fingerprint(identity), {os.fsdecode(k): v for k, v in blobs.items()}


def changed_lines(repo, old_blob, new_blob):
    # A Git pathspec may include descendants when a file becomes a directory.
    # Compare immutable blob IDs instead, including for staged files.
    if not int(old_blob, 16) or not int(new_blob, 16):
        side, oid = ("old", old_blob) if int(old_blob, 16) else ("new", new_blob)
        data = git(repo, "cat-file", "blob", oid)
        if not data or b"\0" in data:
            raise ValueError("binary or empty file requires manual inspection")
        rows = data.removesuffix(b"\n").split(b"\n")
        return {(side, i): row.decode() for i, row in enumerate(rows, 1)}
    patch = git(repo, "diff", "--no-ext-diff", "--no-textconv", "--no-color",
                "--unified=0", old_blob, new_blob, "--")
    lines = {}
    in_hunk = False
    for row in patch.split(b"\n"):
        if row.startswith(b"@@ "):
            match = re.match(rb"@@ -(\d+)(?:,\d+)? \+(\d+)(?:,\d+)? @@", row)
            if not match:
                raise ValueError("unsupported diff format")
            old, new = map(int, match.groups())
            in_hunk = True
        elif in_hunk and row[:1] in (b"+", b"-", b" "):
            if row.startswith(b"-"):
                lines["old", old] = row[1:].decode()
            elif row.startswith(b"+"):
                lines["new", new] = row[1:].decode()
            old += not row.startswith(b"+")
            new += not row.startswith(b"-")
    if not lines:
        raise ValueError("binary or metadata-only change requires manual inspection")
    return lines


def check_relocation(db, current, digest):
    if current["status"] != "verified" or current["digest"] != digest:
        raise ValueError("expected the original verified snapshot")
    original = db.execute("SELECT path FROM local_criteria WHERE run=?", (current["run"],)).fetchone()
    if original is None:
        raise ValueError("missing criteria binding")
    try:
        Path(original["path"]).lstat()
    except FileNotFoundError:
        return
    raise ValueError("original criteria path is still occupied")


def verify_refactor(db, task, attempt, regression, *, review):
    evidence = status(db, review)
    if (evidence["status"] != "verified" or not evidence["base"]
            or evidence["criteria_sha256"] != hashlib.sha256(regression.encode()).hexdigest()
            or not _matches_worktree(evidence)):
        raise ValueError("expected a clean verified commit with the architect's regression criteria")
    db.execute("INSERT INTO refactor_checks VALUES (?,?,?,?)", (task, attempt, review, evidence["head"]))


def solo_refactor(db, run, review):
    with db:
        db.execute("BEGIN IMMEDIATE")
        task = tasks.status(db, run)
        if task.get("execution", {}).get("mode") != "solo":
            raise ValueError("use task-accept for a scheduled refactor")
        if task.get("refactor", {}).get("review") == review:
            return task
        if task["next"] != "verify-refactor":
            raise ValueError("expected a pending solo refactor")
        verify_refactor(db, run, None, task["architecture"]["regression"], review=review)
        return tasks.status(db, run)


def link_review(db, task_id, run, previous, *, relocating, root, base, head, digest, criteria_sha256):
    task = work.progress(db, tasks.status(db, task_id))
    if task["next"] not in ("implement", "local-start") or task["criteria_sha256"] != criteria_sha256:
        raise ValueError("expected a planned task and matching --criteria document")
    if ("steps" in task or "refactor" in task) and task.get("architecture", {}).get("choice") == "refactor-first":
        check = db.execute("""SELECT c.head,r.repo FROM refactor_checks c
            JOIN local_reviews r ON r.run=c.review WHERE c.task=?""", (task_id,)).fetchone()
        if (not check or root != check["repo"] or (base or head) != check["head"]
                or (base and git(root, "merge-base", base, head).decode().strip() != base)):
            raise ValueError("review the feature from the verified refactor commit")
    # Use the recorded outcome. Editing the rejected snapshot makes live status stale.
    current = db.execute("""SELECT r.* FROM task_reviews t JOIN local_reviews r
        ON t.review=r.run WHERE t.task=?""", (task_id,)).fetchone()
    if previous is None:
        if current:
            raise ValueError("task already assigned, resume it by ID")
    else:
        if not current or previous != current["run"]:
            raise ValueError("expected the current review ID for this task")
        if relocating:
            check_relocation(db, current, digest)
        elif current["status"] not in ("changes_requested", "failed", "unverified"):
            raise ValueError("expected a rejected review or unsuccessful check")
        if (root != current["repo"] or base != current["base"]
                or (base is None and head != current["head"])):
            raise ValueError("rework must retain the original worktree and comparison base")
        if current["status"] == "changes_requested" and current["digest"] == digest:
            raise ValueError("expected a changed snapshot after requested changes")
        db.execute("DELETE FROM task_reviews WHERE task=?", (task_id,))
    db.execute("INSERT INTO review_attempts VALUES (?, ?, ?)", (task_id, run, previous))
    db.execute("INSERT INTO task_reviews VALUES (?, ?)", (task_id, run))


def start(db, repo, base, criteria=None, task_id=None, rework=None, *, revalidate=None):
    if rework is not None and revalidate is not None:
        raise ValueError("choose either --rework or --revalidate")
    previous = revalidate if revalidate is not None else rework
    if previous is not None and task_id is None:
        raise ValueError("replacing a review requires --task")
    root = str(Path(repo).resolve())
    if git(root, "rev-parse", "--show-toplevel").removesuffix(b"\n") != os.fsencode(root):
        raise ValueError("--repo must be a worktree root")
    base = revision(root, base) if base is not None else None
    criteria_sha256 = tasks.document(criteria)[1] if criteria is not None else None
    head, digest, blobs = snapshot(root, base, criteria_sha256)
    if not blobs:
        raise ValueError("empty or ambiguous review scope")
    for pair in blobs.values():
        changed_lines(root, *pair)
    run = "local-" + uuid.uuid4().hex
    with db:
        if task_id is not None:
            db.execute("BEGIN IMMEDIATE")
            link_review(db, task_id, run, previous, relocating=revalidate is not None,
                        root=root, base=base, head=head,
                        digest=digest, criteria_sha256=criteria_sha256)
        db.execute("""INSERT INTO local_reviews
            (run, repo, base, head, paths, digest, attempt, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, 'pending')""",
                   (run, root, base, head, json.dumps(list(blobs)), digest, uuid.uuid4().hex))
        if criteria is not None:
            db.execute("INSERT INTO local_criteria VALUES (?, ?, ?)",
                       (run, str(criteria.absolute()), criteria_sha256))
    return status(db, run)


def previous_reviews(db, run):
    history = db.execute("""SELECT r.run, r.attempt, r.digest, r.head, r.status, r.reason,
        r.receipt, d.verdict, d.command_digest, d.verification FROM review_attempts a
        JOIN local_reviews r ON a.previous=r.run
        LEFT JOIN local_decisions d ON d.run=r.run AND d.receipt=r.receipt
        WHERE a.task=? ORDER BY a.rowid""", (run,))
    return [
        dict(row, verification=json.loads(row["verification"]) if row["verification"] else None)
        for row in history]


def development_status(db, run):
    # Read the current pointer and its history from the same ledger revision.
    with db:
        db.execute("BEGIN")
        task = work.progress(db, tasks.status(db, run))
        link = db.execute("""SELECT t.review, r.status FROM task_reviews t
            LEFT JOIN local_reviews r ON t.review=r.run WHERE t.task=?""", (run,)).fetchone()
        if link is None:
            return task
        if task["next"] not in ("implement", "local-start"):
            raise ValueError("review linked before schedule completion, inspect the ledger")
        task["previous_reviews"] = previous_reviews(db, run)
        task["recorded_review_status"] = link["status"]
        evidence = status(db, link["review"])
    if evidence["criteria_sha256"] != task["criteria_sha256"]:
        raise ValueError("review no longer matches task criteria")
    task.update(review=evidence, stage="review", next=evidence["next"], guide="reviewing-code",
                decision=evidence["decision"])
    if task.get("execution", {}).get("mode") == "solo":
        task["guide"] = "reflecting-on-changes"
    if evidence["next"] in ("test", "reconcile", "complete"):
        task["stage"] = "verification"
        task["guide"] = "verifying-changes"
    if evidence["next"] in ("complete", "stop"):
        task["status"] = evidence["status"]
        task["guide"] = None
    return task


def status(db, run):
    row = db.execute("""SELECT r.*, d.verdict, d.command_digest, d.verification,
                               c.path AS criteria_path, c.sha256 AS criteria_sha256
                        FROM local_reviews r LEFT JOIN local_decisions d
                        ON r.run=d.run AND r.receipt=d.receipt
                        LEFT JOIN local_criteria c ON r.run=c.run WHERE r.run=?""", (run,)).fetchone()
    if row is None:
        raise ValueError("unknown local review")
    task = dict(row, schema=1, role="reviewer", scope="staged" if row["base"] is None else "committed")
    task["paths"] = json.loads(row["paths"])
    path = task.pop("criteria_path")
    if path is not None and task["status"] != "cancelled":
        try:
            actual = tasks.document(Path(path))[1]
        except (ValueError, OSError):
            actual = None
        if actual != task["criteria_sha256"]:
            task.update(status="stale", reason="criteria")
    if task["status"] != "cancelled":
        try:
            current = snapshot(task["repo"], task["base"], task["criteria_sha256"])[1]
        except ValueError:
            current = None
        if task["digest"] != current:
            task["status"] = "stale"
    if task["verification"]:
        task["verification"] = json.loads(task["verification"])
    links = rules.for_review(db, run, task["paths"])
    if links:
        task["rules"] = links
        if task["status"] == "verified":
            required = {test for link in links for test in link["tests"]}
            expected = rules.coverage(links, required)
            if (task["verification"] or {}).get("rules") != expected:
                task.update(status="unverified", reason="missing-tests")
    if task["status"] in ("approved", "testing", "verified") and task["verdict"] != "approve":
        task["status"] = "unverified"
    if task["status"] == "verified" and (task["verification"] or {}).get("status") != "verified":
        task["status"] = "unverified"
    task["next"] = {"pending": "review", "checked": "inspect", "approved": "test",
                    "testing": "reconcile", "verified": "complete"}.get(task["status"], "stop")
    task["decision"] = coordination.decision(task["next"], local=True)
    link = db.execute("SELECT task FROM review_attempts WHERE review=?", (run,)).fetchone()
    if link:
        policy = tasks.execution(db, link["task"])
        if policy:
            task["execution"] = policy
            if policy["mode"] == "solo" and task["decision"]["owner"]:
                task["decision"]["owner"] = "self"
    return task


def check(task, report):
    reviewed = report["reviewed"]
    if (not isinstance(reviewed, list) or not all(isinstance(p, str) for p in reviewed)
            or sorted(reviewed) != sorted(task["paths"])):
        return "coverage"
    if not isinstance(report["findings"], list):
        return "findings"
    repo = task["repo"]
    _, digest, blobs = snapshot(repo, task["base"], task["criteria_sha256"])
    if digest != task["digest"]:
        raise ValueError("scope changed during review")
    cache = {}
    for item in report["findings"]:
        if (not isinstance(item, dict) or set(item) != {"path", "side", "line", "quote", "issue"}
                or item["path"] not in reviewed or item["side"] not in ("old", "new")
                or type(item["line"]) is not int or not isinstance(item["quote"], str)
                or not isinstance(item["issue"], str) or not item["issue"].strip()):
            return "finding"
        path = item["path"]
        if path not in cache:
            cache[path] = changed_lines(repo, *blobs[path])
        if cache[path].get((item["side"], item["line"])) != item["quote"]:
            return "citation"
    return None


def finish(db, run, data=None):
    task = status(db, run)
    if data is None and task["status"] in ("checked", "approved", "testing"):
        with db:
            _advance(db, task, "cancelled")
        return status(db, run)
    if task["status"] != "pending":
        raise ValueError("local review is no longer pending")
    state, reason, receipt, count = "cancelled", None, None, None
    if data is not None:
        report = json.loads(data, object_pairs_hook=unique)
        if (not isinstance(report, dict) or set(report) != {"digest", "attempt", "reviewed", "findings"}
                or any(report[k] != task[k] for k in ("digest", "attempt"))):
            raise ValueError("expected a report for this exact review attempt")
        reason = check(task, report)
        state = "failed" if reason else "checked"
        receipt = fingerprint(report)
        if isinstance(report["findings"], list):
            count = len(report["findings"])
    with db:
        updated = db.execute("""UPDATE local_reviews SET status=?, reason=?, receipt=?, findings=?
            WHERE run=? AND attempt=? AND digest=? AND status='pending'""",
            (state, reason, receipt, count, run, task["attempt"], task["digest"]))
        if updated.rowcount != 1:
            raise ValueError("local review already closed")
    return status(db, run)


def check_receipt(db, run, data):
    return _checked_report(db, run, json.loads(data, object_pairs_hook=unique))


def _checked_report(db, run, report):
    task = status(db, run)
    if (task["status"] in ("stale", "cancelled")
            or (task["status"] != "checked" and not task["verdict"])):
        raise ValueError("expected a current checked report")
    if fingerprint(report) != task["receipt"]:
        raise ValueError("report differs from checked evidence")
    return task


def compare(db, left, right, data):
    """Group two current reports by exact citation. Never infer a verdict."""
    reports = json.loads(data, object_pairs_hook=unique)
    if left == right or not isinstance(reports, list) or len(reports) != 2:
        raise ValueError("expected two distinct runs and their ordered reports")
    with db:
        db.execute("BEGIN")
        a = _checked_report(db, left, reports[0])
        b = _checked_report(db, right, reports[1])
        if (a["next"] != "inspect" or b["next"] != "inspect" or
                a["attempt"] == b["attempt"] or a["digest"] != b["digest"]):
            raise ValueError("expected two undecided reviews of the same snapshot")
    groups = {}
    for label, report in zip(("left", "right"), reports):
        for index, finding in enumerate(report["findings"]):
            key = tuple(finding[k] for k in ("path", "side", "line", "quote"))
            groups.setdefault(key, dict(left=[], right=[]))[label].append(index)
    for group in groups.values():
        group["same_text"] = (
            sorted(reports[0]["findings"][i]["issue"] for i in group["left"]) ==
            sorted(reports[1]["findings"][i]["issue"] for i in group["right"]))
    sources = [{key: task[key] for key in ("run", "attempt", "receipt")} for task in (a, b)]
    return dict(schema=1, digest=a["digest"], sources=sources, groups=list(groups.values()),
                next="inspect", decision=a["decision"])


def _advance(db, task, state, reason=None):
    updated = db.execute("""UPDATE local_reviews SET status=?, reason=?
        WHERE run=? AND status=? AND receipt=? AND digest=?""",
        (state, reason, task["run"], task["status"], task["receipt"], task["digest"]))
    if updated.rowcount != 1:
        raise ValueError("review state changed")


def decide(db, run, data, verdict):
    if verdict not in ("approve", "request-changes"):
        raise ValueError("unknown verdict")
    with db:
        db.execute("BEGIN IMMEDIATE")
        task = check_receipt(db, run, data)
        if task["verdict"] == verdict:
            return task
        if task["status"] != "checked":
            raise ValueError("review already decided")
        db.execute("INSERT INTO local_decisions(run, receipt, verdict) VALUES (?, ?, ?)",
                   (run, task["receipt"], verdict))
        _advance(db, task, "approved" if verdict == "approve" else "changes_requested")
    return status(db, run)


def _matches_worktree(task):
    repo = task["repo"]
    diff = ("diff", "--no-ext-diff", "--no-textconv", "--ignore-submodules=none", "--raw")
    return not (git(repo, *diff, "--")
                or (task["base"] and git(repo, *diff, "--cached", task["head"], "--"))
                or git(repo, "ls-files", "--others", "--exclude-standard", "-z"))


def test(db, run, command):
    if not command:
        raise ValueError("supply an authorized test command after --")
    task = status(db, run)
    if task["status"] != "approved" or not _matches_worktree(task):
        raise ValueError("expected an approved review and matching clean worktree")
    with db:
        if "rules" in task:
            db.execute("INSERT INTO rule_checks VALUES (?, ?)", (run, task["criteria_sha256"]))
        _advance(db, task, "testing")
        db.execute("UPDATE local_decisions SET command_digest=? WHERE run=?",
                   (fingerprint(command), run))
    task["status"] = "testing"
    try:
        evidence = checks.execute(task["repo"], command, task.get("rules"))
        if status(db, run)["status"] != "testing" or not _matches_worktree(task):
            evidence = dict(status="unverified", reason="drift")
    except KeyboardInterrupt:
        evidence = dict(status="unverified", reason="interrupted")
    except (OSError, ValueError):
        evidence = dict(status="unverified", reason="unavailable")
    with db:
        _advance(db, task, evidence["status"], evidence["reason"])
        db.execute("UPDATE local_decisions SET verification=? WHERE run=?",
                   (json.dumps(evidence), run))
    return status(db, run)


def lines(db, run, index, offset):
    """Page the same immutable changed lines used by the citation checker."""
    task = status(db, run)
    if task["next"] not in ("review", "inspect"):
        raise ValueError("expected an active local review or inspection")
    if not 0 <= index < len(task["paths"]) or offset < 0:
        raise ValueError("invalid file index or offset")
    path = task["paths"][index]
    _, digest, blobs = snapshot(task["repo"], task["base"], task["criteria_sha256"])
    if digest != task["digest"]:
        raise ValueError("scope changed during review")
    changes = changed_lines(task["repo"], *blobs[path])
    if offset >= len(changes):
        raise ValueError("offset outside changed lines")
    page = []
    size = 0
    for (side, line), quote in islice(changes.items(), offset, offset + 100):
        size += len(json.dumps(quote))
        if size > 65536:
            if not page:
                raise ValueError("oversized line requires manual inspection")
            break
        page.append(dict(side=side, line=line, quote=quote))
    end = offset + len(page)
    return dict(schema=1, run=run, attempt=task["attempt"], digest=digest, path=path,
                lines=page, next_offset=end if end < len(changes) else None)
