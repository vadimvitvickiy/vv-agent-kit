import argparse
import json
import sqlite3
import sys
from contextlib import closing
from functools import partial
from pathlib import Path

from . import briefs, coordination, diagnostics, edit, host, local, loop, profiles, review, rules, scope, tasks, work


def main():
    parser = argparse.ArgumentParser(description="Coordinate local development tasks, Git reviews and synthetic checks")
    parser.add_argument("--state", default=".agents/state/vvkit.sqlite")
    parser.add_argument("--profiles", type=Path)
    commands = parser.add_subparsers(dest="command", required=True)
    trial = commands.add_parser("edit-project", help="repair one integer expression in a trusted clone")
    for field in ("repo", "source", "tests", "function", "allow-brief-sha256"):
        trial.add_argument("--" + field, required=True)
    trial.add_argument("--brief", type=Path, required=True)
    trial.add_argument("--allow-model", choices=(profiles.HARNESS_MODEL, profiles.DIRECT_MODEL), required=True)
    commands.add_parser("edit-list", help="recover edit trial IDs without repeating work")
    demo = commands.add_parser("loop-start", help="create a disposable offline delivery exercise")
    demo.add_argument("--budget", type=int, default=8)
    advance = commands.add_parser("loop-run", help="advance the offline exercise")
    advance.add_argument("run")
    advance.add_argument("--once", action="store_true")
    advance.add_argument("--allow-model", choices=(profiles.HARNESS_MODEL, profiles.DIRECT_MODEL),
                         help="authorize one synthetic DeepSeek repair proposal")
    project = commands.add_parser("project-save", help="save a local project context snapshot")
    project.add_argument("--name", required=True)
    project.add_argument("--context", type=Path, required=True)
    projects = commands.add_parser("project-list", help="find saved snapshots and recorded task progress")
    projects.add_argument("--name", help="only include snapshots of this project name")
    show = commands.add_parser("project-show", help="recover a saved project context by ID")
    show.add_argument("project")
    commands.add_parser("task-list", help="find task IDs in this ledger without running checks")
    for name in ("trace", "troubleshoot"):
        commands.add_parser(name, help="inspect recorded workflow events").add_argument("reference")
    assessment = commands.add_parser("task-assess", help="pin the architect's pre-design decision")
    assessment.add_argument("run")
    assessment.add_argument("--file", type=Path, required=True)
    history = commands.add_parser("rule-history", help="find recorded tasks and evidence for a rule")
    history.add_argument("rule")
    history.add_argument("--name", required=True, help="project name across context snapshots")
    impact = commands.add_parser("rule-impact", help="find candidate rules for a local diff")
    impact.add_argument("--name", required=True, help="project name across context snapshots")
    impact.add_argument("--base", required=True)
    impact.add_argument("--repo", default=".")
    task = commands.add_parser("task-start", help="capture requirements against a project snapshot")
    task.add_argument("--mode", choices=coordination.MODES)
    task.add_argument("--guidance", choices=profiles.GUIDANCE)
    prerequisite = commands.add_parser("task-refactor", help="bind a verified solo refactor")
    prerequisite.add_argument("run")
    prerequisite.add_argument("--review", required=True)
    task.add_argument("--project", required=True)
    task.add_argument("--objective", required=True)
    criteria = task.add_mutually_exclusive_group(required=True)
    criteria.add_argument("--criteria", type=Path)
    criteria.add_argument("--rules", type=Path, help="versioned JSON criteria with required test IDs")
    record = commands.add_parser("task-record", help="record a completed design or plan")
    record.add_argument("run")
    record.add_argument("--stage", choices=("design", "plan"), required=True)
    record.add_argument("--file", type=Path, required=True)
    export = commands.add_parser("task-export", help="recover a pinned document into a new private file")
    export.add_argument("run")
    export.add_argument("--document", required=True, choices=tasks.DOCUMENTS)
    export.add_argument("--output", required=True, type=Path)
    for name in ("schedule", "claim", "brief", "guide", "submit", "accept", "return"):
        assignment = commands.add_parser("task-" + name)
        assignment.add_argument("run")
        if name == "schedule":
            assignment.add_argument("--roles", type=Path, help="bind local profiles and guidance by role")
        elif name == "claim":
            assignment.add_argument("step")
            assignment.add_argument("--worker", required=True)
        else:
            assignment.add_argument("attempt")
        if name in ("submit", "accept", "return"):
            assignment.add_argument("--digest", required=name != "return")
        if name == "accept":
            assignment.add_argument("--refactor-review", help="verified committed prerequisite review ID")
        if name in ("schedule", "submit", "return"):
            assignment.add_argument("--file", type=Path, required=True)
    commands.add_parser("routes", help="inspect worker profiles without starting a review")
    guide = commands.add_parser("guide", help="list or read portable workflow guidance")
    guide.add_argument("name", nargs="?")
    guide.add_argument("--reference")
    inventory = commands.add_parser("scope")
    inventory.add_argument("--base", required=True)
    inventory.add_argument("--repo", default=".")
    local_start = commands.add_parser("local-start")
    local_start.add_argument("--repo", required=True)
    local_start.add_argument("--task", help="attach this review to a planned development task")
    replacement = local_start.add_mutually_exclusive_group()
    replacement.add_argument("--rework", help="replace this task's failed or rejected review by ID")
    replacement.add_argument("--revalidate", help="review again by ID after verified criteria moved")
    local_start.add_argument("--criteria", type=Path, help="bind a local acceptance document")
    target = local_start.add_mutually_exclusive_group(required=True)
    target.add_argument("--base")
    target.add_argument("--staged", action="store_true")
    brief = commands.add_parser("local-brief", help="describe the next local role without dispatch")
    brief.add_argument("run")
    brief.add_argument("--guidance", choices=profiles.GUIDANCE)
    brief.add_argument("--criteria", type=Path, help="include matching local criteria in this brief")
    lines = commands.add_parser("local-lines", help="read changed lines for one assigned file")
    lines.add_argument("run")
    lines.add_argument("--file", type=int, required=True)
    lines.add_argument("--offset", type=int, default=0)
    compare = commands.add_parser("local-compare", help="compare two checked reports without deciding")
    compare.add_argument("left")
    compare.add_argument("right")
    for name in ("local-submit", "local-check"):
        commands.add_parser(name).add_argument("run")
    decision = commands.add_parser("local-decide")
    decision.add_argument("run")
    decision.add_argument("--verdict", choices=("approve", "request-changes"), required=True)
    test = commands.add_parser("local-test")
    test.add_argument("run")
    test.add_argument("argv", nargs=argparse.REMAINDER)
    start = commands.add_parser("start")
    start.add_argument("--fixture", choices=review.FIXTURES, default="weekly")
    start.add_argument("--profile", default="offline")
    correct = commands.add_parser("correct")
    correct.add_argument("run")
    correct.add_argument("--strategy", choices=["fresh"], required=True)
    for name in ("coordinate", "preview", "dispatch", "verify", "resume", "status", "cancel"):
        action = commands.add_parser(name)
        action.add_argument("run")
        if name == "dispatch":
            action.add_argument("--allow-model")
            action.add_argument("--worker", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "guide":
            from . import guides
            print(json.dumps(guides.read(args.name, args.reference)))
            return 0
        if args.command == "scope":
            print(json.dumps(scope.inventory(args.repo, args.base)))
            return 0
        routes = profiles.BUILTINS.copy()
        if args.profiles:
            routes.update(profiles.parse(args.profiles.read_text()))
        if args.command == "routes":
            print(json.dumps(host.routes(routes)))
            return 0
        with closing(review.connect(args.state)) as db:
            if args.command == "edit-list":
                print(json.dumps([json.loads(r[0]) for r in db.execute(
                    "SELECT receipt FROM edit_trials ORDER BY rowid DESC")]))
                return 0
            if args.command == "edit-project" or (
                    args.command in ("resume", "status") and args.run.startswith("edit-")):
                if args.command == "edit-project":
                    result = edit.run(db, args.repo, args.source, args.tests, args.function,
                                      args.brief, args.allow_model, args.allow_brief_sha256)
                else:
                    result = edit.read(db, args.run)
                print(json.dumps(result))
                return int(result["status"] != "verified")
            if args.command in ("loop-start", "loop-run") or (
                    args.command in ("resume", "status") and args.run.startswith("loop-")):
                loop.install(db)
                if args.command == "loop-start":
                    result = loop.start(db, args.budget)
                elif args.command == "loop-run":
                    result = loop.advance(db, args.run, args.once, args.allow_model)
                else:
                    result = loop.status(db, args.run)
                print(json.dumps(result))
                return int(result["next"] in ("escalate", "reconcile"))
            if args.command == "project-save":
                print(json.dumps(tasks.save_project(db, args.name, args.context)))
                return 0
            if args.command == "project-list":
                print(json.dumps(tasks.projects(db, args.name)))
                return 0
            if args.command == "project-show":
                print(json.dumps(tasks.project_context(db, args.project)))
                return 0
            if args.command == "task-list":
                print(json.dumps(tasks.inventory(db)))
                return 0
            if args.command == "rule-history":
                print(json.dumps(rules.history(db, args.name, args.rule)))
                return 0
            if args.command == "rule-impact":
                print(json.dumps(rules.impact(db, args.name, scope.inventory(args.repo, args.base))))
                return 0
            if args.command in ("trace", "troubleshoot"):
                result = diagnostics.inspect(db, args.reference)
                if args.command == "troubleshoot":
                    result["investigation"] = diagnostics.troubleshoot(result, args.reference)
            elif args.command == "task-assess":
                result = tasks.assess(db, args.run, work.read_json(args.file))
            elif args.command == "task-start":
                result = tasks.start(db, args.project, args.objective, args.criteria or args.rules,
                                     versioned=args.rules is not None, mode=args.mode, guidance=args.guidance)
            elif args.command == "task-refactor":
                result = local.solo_refactor(db, args.run, args.review)
            elif args.command == "task-export":
                result = tasks.export(db, args.run, args.document, args.output)
            elif args.command == "task-claim":
                result = work.claim(db, args.run, args.step, args.worker)
            elif args.command == "task-brief":
                result = work.brief(db, args.run, args.attempt)
            elif args.command == "task-guide":
                result = work.guide(db, args.run, args.attempt)
            elif args.command.startswith("task-"):
                if args.command == "task-record":
                    tasks.record(db, args.run, args.stage, args.file)
                elif args.command == "task-schedule":
                    work.schedule(db, args.run, args.file, routes, args.roles)
                else:
                    prerequisite = getattr(args, "refactor_review", None)
                    verify = partial(local.verify_refactor, review=prerequisite) if prerequisite else None
                    work.transition(db, args.run, args.attempt, args.command[5:],
                                    getattr(args, "file", None), getattr(args, "digest", None),
                                    verify_refactor=verify)
                result = local.development_status(db, args.run)
            elif getattr(args, "run", "").startswith("task-"):
                if args.command not in ("resume", "coordinate", "status"):
                    raise ValueError("development tasks cannot use review actions")
                result = local.development_status(db, args.run)
            elif args.command == "local-start":
                result = local.start(db, args.repo, args.base, args.criteria, args.task,
                                     rework=args.rework, revalidate=args.revalidate)
            elif args.command == "local-brief":
                result = briefs.local_brief(local.status(db, args.run), args.guidance)
                if args.criteria is not None:
                    content, digest = tasks.document(args.criteria)
                    if digest != result.get("criteria_sha256"):
                        raise ValueError("criteria differ from this assignment")
                    result["criteria"] = content
            elif args.command == "local-lines":
                print(json.dumps(local.lines(db, args.run, args.file, args.offset)))
                return 0
            elif args.command == "local-compare":
                print(json.dumps(local.compare(db, args.left, args.right, sys.stdin.read())))
                return 0
            elif args.command == "local-decide":
                result = local.decide(db, args.run, sys.stdin.read(), args.verdict)
            elif args.command == "local-test":
                result = local.test(db, args.run, args.argv)
            elif args.command == "local-check":
                result = local.check_receipt(db, args.run, sys.stdin.read())
            elif args.command == "local-submit":
                result = local.finish(db, args.run, sys.stdin.read())
            elif getattr(args, "run", "").startswith("local-"):
                if args.command == "cancel":
                    result = local.finish(db, args.run)
                elif args.command in ("coordinate", "status", "resume"):
                    result = local.status(db, args.run)
                else:
                    raise ValueError("local reviews cannot dispatch to workers")
            elif args.command == "start":
                result = review.status(db, review.start(db, args.fixture, args.profile, routes))
            elif args.command == "correct":
                result = review.status(db, review.correct(db, args.run, args.strategy, routes))
            elif args.command == "coordinate":
                result = review.coordinate(db, args.run, routes)
                print(json.dumps(result))
                return int(result["next"] in ("stop", "restore_profile", "consider_fresh"))
            elif args.command == "preview":
                result = review.preview(db, args.run, routes)
            elif args.command == "dispatch":
                result = review.dispatch(db, args.run, args.allow_model, routes,
                                         worker_path=args.worker)
            else:
                result = getattr(review, args.command)(db, args.run)
            print(json.dumps(result))
            if result.get("next") == "stop" and args.command == "coordinate":
                return 1
            return int(result.get("status") in ("failed", "unverified", "stale", "changes_requested"))
    except (ValueError, RuntimeError, OSError, sqlite3.Error) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    raise SystemExit(main())
