#!/usr/bin/env python3
"""Run Python unittest discovery and publish counts for an optional vvkit local-test."""
import argparse
import json
import os
import sys
import time
import unittest
from pathlib import Path


class Counts(unittest.TextTestResult):
    passed = 0

    def addSuccess(self, test):
        super().addSuccess(test)
        self.passed += 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-s", "--start-directory", default=".")
    parser.add_argument("-p", "--pattern", default="test*.py")
    args = parser.parse_args()
    directory = os.environ.get("KIT_TEST_LOG_DIR")
    if directory:
        receipt = Path(directory) / "vvkit-result.json"
        receipt.parent.mkdir(parents=True, exist_ok=True)
        receipt.write_text("{}")
    started = int(time.time())
    sys.path.insert(0, os.getcwd())
    suite = unittest.defaultTestLoader.discover(args.start_directory, args.pattern)
    result = unittest.TextTestRunner(resultclass=Counts).run(suite)
    failed = len(result.errors) + len(result.failures) + len(result.unexpectedSuccesses)
    code = int(bool(failed) or not result.passed)
    if directory:
        receipt.write_text(json.dumps(dict(started=started, passed=result.passed, failed=failed, exit=code)))
    if not result.passed:
        print("No passing tests", file=sys.stderr)
    return code


if __name__ == "__main__":
    sys.exit(main())
