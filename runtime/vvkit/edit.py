"""Run a bounded expression repair in a disposable clone of a trusted project."""
import ast
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import uuid

from . import host, local, profiles, tasks

# The checker runs trusted project tests. The worker cannot choose the command.
RUNNER = """
import json, sys, unittest
sys.path.insert(0, '.')
suite = unittest.defaultTestLoader.loadTestsFromName(sys.argv[1])
r = unittest.TestResult()
suite.run(r)
print(json.dumps(dict(ran=r.testsRun, failed=len(r.failures), errors=len(r.errors),
                      skipped=len(r.skipped)+len(r.expectedFailures)+len(r.unexpectedSuccesses))))
"""


def check(repo, tests):
    result = subprocess.run([sys.executable, "-I", "-S", "-B", "-c", RUNNER, tests.stem],
                            cwd=repo, env=host.child_environment(), timeout=30, check=True,
                            stdout=subprocess.PIPE, text=True)
    counts = json.loads(result.stdout)
    if counts["errors"] or counts["skipped"] or counts["ran"] < 1:
        raise ValueError("require a nonempty suite without loading errors or skipped tests")
    return counts


def replacement(source, function, answer):
    if not isinstance(answer, dict) or set(answer) != {"expression"}:
        raise ValueError("expected one expression")
    text = answer["expression"]
    if not isinstance(text, str) or not re.fullmatch(r"[a-zA-Z0-9_ ()+*/%-]{1,160}", text):
        raise ValueError("invalid arithmetic expression")
    try:
        tree = ast.parse(text.strip(), mode="eval")
        functions = [f for f in ast.parse(source).body
                     if isinstance(f, ast.FunctionDef) and f.name == function]
    except (SyntaxError, RecursionError) as exc:
        raise ValueError("invalid Python syntax") from exc
    if len(functions) != 1 or not isinstance(functions[0].body[-1], ast.Return):
        raise ValueError("expected a function ending with a return")
    fn = functions[0]
    names = {a.arg for a in fn.args.posonlyargs + fn.args.args + fn.args.kwonlyargs}
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and node.id in names:
            continue
        if isinstance(node, ast.Constant) and type(node.value) is int and node.value <= 1000000:
            continue
        if not isinstance(node, (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Add, ast.Sub,
                                 ast.USub, ast.UAdd, ast.Mult, ast.FloorDiv, ast.Mod, ast.Load)):
            raise ValueError("only integer arithmetic on parameters is permitted")
    value = fn.body[-1].value
    if value is None or value.lineno != value.end_lineno:
        raise ValueError("expected a single-line return expression")
    lines = source.splitlines(keepends=True)
    line = lines[value.lineno-1].encode()
    expression = ast.unparse(tree)
    lines[value.lineno-1] = (line[:value.col_offset] + expression.encode() + line[value.end_col_offset:]).decode()
    return "".join(lines)


def git(repo, *args):
    return local.git(repo, "-c", "core.hooksPath=/dev/null", "-c", "commit.gpgsign=false",
                     "-c", "user.name=vvkit trial", "-c", "user.email=trial@example.invalid",
                     *args).decode().strip()


def save(db, record):
    with db:
        db.execute("INSERT OR REPLACE INTO edit_trials VALUES (?,?)",
                   (record["run"], json.dumps(record)))


def read(db, run):
    row = db.execute("SELECT receipt FROM edit_trials WHERE run=?", (run,)).fetchone()
    if not row:
        raise ValueError("unknown edit trial")
    return json.loads(row[0])


def run(db, repo, source, tests, function, brief, model, approved_digest):
    root = Path(repo).resolve()
    if Path(git(root, "rev-parse", "--show-toplevel")) != root:
        raise ValueError("expected the root of a trusted project")
    if source == tests or not all(re.fullmatch(r"[A-Za-z_]\w*\.py", f) for f in (source, tests)):
        raise ValueError("choose distinct top-level Python modules")
    if model not in (profiles.HARNESS_MODEL, profiles.DIRECT_MODEL):
        raise ValueError("unsupported route")
    route = dict(runtime="harness" if model == profiles.HARNESS_MODEL else "deepseek", model=model)
    text, digest = tasks.document(brief)
    if digest != approved_digest:
        raise ValueError("brief differs from the approved digest")
    host.check_route(route, None)
    prompt = (text + '\nUse no tools. Return only JSON {"expression":"..."} containing a single '
              'Python integer expression using the named parameters, parentheses, + - * // or %.')
    base = local.revision(root, "HEAD")
    record = dict(schema=1, run="edit-"+uuid.uuid4().hex, base=base, source=source,
                  function=function, tests=tests, requested_model=model, brief_sha256=digest,
                  prompt_sha256=hashlib.sha256(prompt.encode()).hexdigest(), status="baseline")
    save(db, record)
    with tempfile.TemporaryDirectory() as temp:
        clone = Path(temp) / "trial"
        git(root, "clone", "-q", "--no-local", "--no-checkout", "--", str(root), str(clone))
        git(clone, "checkout", "-q", "--detach", base)
        path = clone / source
        for name in (source, tests):
            if (clone/name).is_symlink() or not (clone/name).is_file():
                raise ValueError("expected regular source and test modules")
        original = path.read_bytes().decode()
        before = check(clone, Path(tests))
        record.update(before=before, status="no_failure" if not before["failed"] else "reconcile")
        save(db, record)
        if not before["failed"]:
            return record
        answer = host.invoke(route, prompt, None)
        try:
            updated = replacement(original, function, answer)
        except ValueError:
            record.update(status="rejected", reason="invalid_proposal")
            save(db, record)
            return record
        path.write_bytes(updated.encode())
        record.update(status="checking", candidate_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
        save(db, record)
        try:
            after = check(clone, Path(tests))
        except (ValueError, subprocess.SubprocessError):
            record.update(status="rejected", reason="invalid_check")
            save(db, record)
            return record
        record["after"] = after
        if after["failed"] or after["ran"] != before["ran"]:
            record.update(status="rejected")
            save(db, record)
            return record
        if (git(clone, "status", "--porcelain") != "M " + source
                or path.is_symlink() or path.read_bytes() != updated.encode()
                or local.revision(clone, "HEAD") != base or local.revision(root, "HEAD") != base):
            raise ValueError("unexpected project drift")
        git(clone, "commit", "-qm", "Repair " + function, "--", source)
        commit = local.revision(clone, "HEAD")
        if (git(clone, "diff", "--name-only", base, commit) != source
                or local.git(clone, "show", commit + ":" + source) != updated.encode()):
            raise ValueError("unexpected committed change")
        branch = "vvkit/" + record["run"]
        record.update(status="publishing", branch=branch, commit=commit)
        save(db, record)
        git(root, "fetch", "-q", "--no-tags", "--no-write-fetch-head", str(clone),
            "HEAD:refs/heads/" + branch)
        if local.revision(root, "refs/heads/" + branch) != commit:
            raise ValueError("unexpected result branch")
        record.update(status="verified")
        save(db, record)
        return record
