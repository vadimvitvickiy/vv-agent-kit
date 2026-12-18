#!/usr/bin/env bash
# Produce a fresh architecture-discovery baseline, never reuse a previous result.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
inputs="$here/inputs/reader"
if [[ $# -gt 1 || ( $# == 1 && $1 != --documented ) ]]; then
  echo "Usage: $0 [--documented]" >&2; exit 2
fi
gen=${XCODEGEN:-xcodegen}
command -v "$gen" >/dev/null || { echo 'Install XcodeGen or set XCODEGEN to its executable.' >&2; exit 1; }
mkdir -p "$here/runs"
run=$(mktemp -d "$here/runs/a.XXXXXX")
cd "$run"
cp "$here/scenario-a.md" REQUEST.md
cp -R "$here/../../START.md" "$here/../../framework" .
mkdir -p Reader/Reader/{API,UI} Reader/ReaderTests
cd Reader
cp "$inputs/project.yml.in" project.yml
cp "$inputs/AppDelegate.swift.in" Reader/AppDelegate.swift
cp "$inputs/ReaderViews.swift.in" Reader/UI/ReaderViews.swift
cp "$inputs/ReaderAPI.swift.in" Reader/API/ReaderAPI.swift
cp "$inputs/FakeAPITests.swift.in" ReaderTests/FakeAPITests.swift
printf '%s\n' '.build/' 'DerivedData/' 'xcuserdata/' '*.xcuserstate' '.DS_Store' > .gitignore
"$gen" generate >&2
git init -q -b main
git add .gitignore project.yml Reader ReaderTests Reader.xcodeproj
if [[ ${1:-} == --documented ]]; then
  cp "$inputs/project-docs/BUILD.md.in" BUILD.md
  cp "$inputs/project-docs/AGENTS.md.in" AGENTS.md
  cp "$inputs/project-docs/ARCHITECTURE.md.in" ARCHITECTURE.md
  cp "$inputs/project-docs/Feed.md.in" Reader/Feed.md
  git add BUILD.md AGENTS.md ARCHITECTURE.md Reader/Feed.md
fi
git -c user.name='Scenario starter' -c user.email='starter@example.invalid' -c commit.gpgsign=false commit -qm 'Baseline: static reader with a disconnected simulated backend'
printf '%s\n' "$run"
