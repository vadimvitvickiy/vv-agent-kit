import argparse
import json
import sqlite3
from contextlib import closing
from pathlib import Path

from . import profiles, review, scope


def main():
    parser = argparse.ArgumentParser(description="Run a synthetic weekly recurrence review")
    parser.add_argument("--state", default=".agents/state/vvkit.sqlite")
    parser.add_argument("--profiles", type=Path)
    commands = parser.add_subparsers(dest="command", required=True)
    inventory = commands.add_parser("scope")
    inventory.add_argument("--base", required=True)
    inventory.add_argument("--repo", default=".")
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
        if args.command == "scope":
            print(json.dumps(scope.inventory(args.repo, args.base)))
            return 0
        routes = profiles.BUILTINS.copy()
        if args.profiles:
            routes.update(profiles.parse(args.profiles.read_text()))
        with closing(review.connect(args.state)) as db:
            if args.command == "start":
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
            return int(result["status"] in ("failed", "unverified", "stale"))
    except (ValueError, RuntimeError, OSError, sqlite3.Error) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    raise SystemExit(main())
