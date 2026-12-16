import argparse
import json
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

from . import briefs, host, local, profiles, review, scope


def main():
    parser = argparse.ArgumentParser(description="Review local Git changes or run a synthetic worker check")
    parser.add_argument("--state", default=".agents/state/vvkit.sqlite")
    parser.add_argument("--profiles", type=Path)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("routes", help="inspect worker profiles without starting a review")
    guide = commands.add_parser("guide", help="list or read portable workflow guidance")
    guide.add_argument("name", nargs="?")
    guide.add_argument("--reference")
    inventory = commands.add_parser("scope")
    inventory.add_argument("--base", required=True)
    inventory.add_argument("--repo", default=".")
    local_start = commands.add_parser("local-start")
    local_start.add_argument("--repo", required=True)
    local_start.add_argument("--criteria", type=Path, help="bind a local acceptance document")
    target = local_start.add_mutually_exclusive_group(required=True)
    target.add_argument("--base")
    target.add_argument("--staged", action="store_true")
    brief = commands.add_parser("local-brief", help="describe the next local role without dispatch")
    brief.add_argument("run")
    brief.add_argument("--guidance", choices=profiles.GUIDANCE, default="native")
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
            if args.command == "local-start":
                result = local.start(db, args.repo, args.base, args.criteria)
            elif args.command == "local-brief":
                result = briefs.local_brief(local.status(db, args.run), args.guidance)
                if args.criteria is not None:
                    content, digest = local.read_criteria(args.criteria)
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
                if args.command == "coordinate":
                    print(json.dumps(result))
                    return int(result["next"] == "stop")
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
            return int(result["status"] in ("failed", "unverified", "stale", "changes_requested"))
    except (ValueError, RuntimeError, OSError, sqlite3.Error) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    raise SystemExit(main())
