#!/usr/bin/env bash
# Produce a fresh architecture-discovery baseline, never reuse a previous result.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
inputs="$here/inputs/reader"
if [[ $# -gt 1 || ( $# == 1 && $1 != --documented ) ]]; then
  echo "Usage: $0 [--documented]" >&2; exit 2
fi
gen=${TUIST:-tuist}
command -v "$gen" >/dev/null || { echo 'Install Tuist or set TUIST to its executable.' >&2; exit 1; }
if ! "$gen" generate run --help | grep -- '--cache-profile' >/dev/null; then
  echo 'Use Tuist with generate --cache-profile support (tested on 4.220.1).' >&2; exit 1
fi
run=$(mktemp -d "${TMPDIR:-/tmp}/reader-a.XXXXXX")
python3 "$here/../evaluations/bundle.py" "$run"
cd "$run"
cp "$here/scenario-a.md" REQUEST.md
mkdir -p Reader/Reader/{API,UI} Reader/ReaderTests
cd Reader
cp "$inputs/Project.swift.in" Project.swift
cp "$inputs/AppDelegate.swift.in" Reader/AppDelegate.swift
cp "$inputs/ReaderViews.swift.in" Reader/UI/ReaderViews.swift
cp "$inputs/ReaderAPI.swift.in" Reader/API/ReaderAPI.swift
cp "$inputs/FakeAPITests.swift.in" ReaderTests/FakeAPITests.swift
printf '%s\n' '.build/' 'DerivedData/' 'xcuserdata/' '*.xcuserstate' '.DS_Store' > .gitignore
git init -q -b main
TUIST_DISABLE_ANALYTICS=1 "$gen" generate --no-open --cache-profile none >&2
git add .gitignore Project.swift Reader ReaderTests Reader.xcodeproj Reader.xcworkspace Derived
if [[ ${1:-} == --documented ]]; then
  cp "$inputs/project-docs/BUILD.md.in" BUILD.md
  cp "$inputs/project-docs/AGENTS.md.in" AGENTS.md
  cp "$inputs/project-docs/ARCHITECTURE.md.in" ARCHITECTURE.md
  cp "$inputs/project-docs/Feed.md.in" Reader/Feed.md
  git add BUILD.md AGENTS.md ARCHITECTURE.md Reader/Feed.md
fi
git -c user.name='Scenario starter' -c user.email='starter@example.invalid' -c commit.gpgsign=false commit -qm 'Baseline: static reader with a disconnected simulated backend'
printf '%s\n' "$run"
