#!/usr/bin/env bash
# Continue an existing local run, including uncommitted sources but not its Git or build state.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
if [[ $# != 1 ]]; then echo "Usage: $0 <prior-run-directory>" >&2; exit 2; fi
src=$(cd "$1/Reader" && pwd -P)
for path in Reader ReaderTests project.yml Reader.xcodeproj/project.pbxproj .gitignore; do
  [[ -e "$src/$path" ]] || { echo "Missing $path in $src" >&2; exit 1; }
done
[[ -d "$src/.git" ]] || { echo 'Expected a generated local Reader checkout.' >&2; exit 1; }
if cmp -s "$src/Reader/AppDelegate.swift" "$here/inputs/reader/AppDelegate.swift.in" &&
   cmp -s "$src/Reader/UI/ReaderViews.swift" "$here/inputs/reader/ReaderViews.swift.in"; then
  echo 'The reader still uses the static starter. Supply an implemented A run.' >&2
  exit 1
fi
mkdir -p "$here/runs"
run=$(mktemp -d "$here/runs/a2.XXXXXX")
cp "$here/scenario-a2.md" "$run/REQUEST.md"
cp -R "$here/../../START.md" "$here/../../framework" "$run/"
mkdir "$run/Reader"
(cd "$src" && git ls-files -z --cached --others --exclude-standard | while IFS= read -r -d '' path; do
  [[ -f "$path" || -L "$path" ]] || continue
  mkdir -p "$run/Reader/$(dirname "$path")"
  cp -P "$path" "$run/Reader/$path"
done)
cd "$run/Reader"
git init -q -b main
git add -A
git -c user.name='Scenario starter' -c user.email='starter@example.invalid' -c commit.gpgsign=false commit -qm 'Baseline: previous offline reader solution'
printf '%s\n' "$run"
