#!/usr/bin/env bash
# Run this project's tests.
#
# Usage: scripts/test.sh [--require-pass IMPORT_PATH TEST] [-run PATTERN] [package...]     (defaults to ./...)
#
# KIT_TEST_RACE=0 drops -race where cgo is unavailable. KIT_TEST_TIMEOUT sets the
# go test timeout (default 10m).
set -uo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.." || exit 1

command -v go >/dev/null 2>&1 || { printf 'go not found on PATH\n' >&2; exit 1; }

REQUIRED_PACKAGE=""
REQUIRED_TEST=""
RUN=()
while [ $# -gt 0 ]; do
  case "$1" in
    --require-pass)
      if [ -n "$REQUIRED_PACKAGE" ] || [ -z "${2:-}" ] || [ -z "${3:-}" ]; then
        printf 'Expected one --require-pass IMPORT_PATH TEST\n' >&2
        exit 2
      fi
      command -v jq >/dev/null 2>&1 || { printf 'Exact selection requires jq\n' >&2; exit 1; }
      REQUIRED_PACKAGE="$2"; REQUIRED_TEST="$3"; shift 3 ;;
    -run)      RUN=(-run "$2"); shift 2 ;;
    -h|--help) sed -n '2,14p' "${BASH_SOURCE[0]}"; exit 0 ;;
    *)         break ;;
  esac
done
[ $# -gt 0 ] || set -- ./...

# -count=1: a cached result is replayed without running anything, so a green run
#   could be last week's.
# -shuffle=on: order-dependent tests fail here rather than on someone else's
#   machine; the seed is printed, so a failure can be replayed with -shuffle=<seed>.
# -race: a data race is a bug the tests only catch when the detector is on.
FLAGS=(-count=1 -shuffle=on -timeout="${KIT_TEST_TIMEOUT:-10m}")
[ "${KIT_TEST_RACE:-1}" = "0" ] || FLAGS+=(-race)

KIT_LOG_ROOT="${KIT_LOG_ROOT:-.build/reports}"
LOG_DIR="${KIT_TEST_LOG_DIR:-$KIT_LOG_ROOT/test-runs}"
LOG="$LOG_DIR/go-test.json"
ERR="$LOG_DIR/go-test.stderr"
COUNTS="$LOG_DIR/go-test.counts"
mkdir -p "$LOG_DIR" || exit 1

START="$(date +%s)"
rm -f "$COUNTS" || exit 1
go test -json "${FLAGS[@]}" ${RUN[@]+"${RUN[@]}"} "$@" >"$LOG" 2>"$ERR"
STATUS=$?

# Counts come from the JSON stream, never the exit code: a -run pattern that
# matches nothing prints "[no tests to run]" and exits 0. Only top-level tests
# are counted — subtests contain a "/" — so a table test counts once.
awk -v counts="$COUNTS" '
  function val(key,   re) {
    re = "\"" key "\":\"[^\"]*\""
    if (match($0, re)) return substr($0, RSTART + length(key) + 4, RLENGTH - length(key) - 5)
    return ""
  }
  function unescape(s) {
    gsub(/\\n/, "\n", s); gsub(/\\t/, "\t", s); gsub(/\\"/, "\"", s)
    return s
  }
  {
    action = val("Action"); pkg = val("Package"); test = val("Test")
    if (action == "output" || action == "build-output") {
      i = index($0, "\"Output\":\"")
      if (i) {
        # The value ends at the first unescaped quote; fields may follow it.
        out = substr($0, i + 10)
        if (match(out, /^([^"\\]|\\.)*/)) out = substr(out, 1, RLENGTH)
        if (action == "build-output") build = build unescape(out)
        else text[pkg SUBSEP test] = text[pkg SUBSEP test] unescape(out)
      }
      next
    }
    if (test != "" && index(test, "/") == 0) {
      if (action == "pass") pass++
      else if (action == "skip") skip++
      else if (action == "fail") { fail++; failed[pkg SUBSEP test] = 1 }
    }
    if (test == "" && action == "fail") failedpkg[pkg] = 1
  }
  END {
    for (k in failed) { split(k, part, SUBSEP); printf "\n--- FAIL: %s  %s\n%s", part[2], part[1], text[k] }
    if (build != "") printf "\n--- build errors\n%s", build
    for (p in failedpkg) if ((p SUBSEP "") in text) printf "\n--- %s\n%s", p, text[p SUBSEP ""]
    printf "%d %d %d\n", pass, fail, skip > counts
  }
' "$LOG" || exit 1

read -r PASSED FAILED SKIPPED <"$COUNTS" 2>/dev/null || { PASSED=0; FAILED=0; SKIPPED=0; }
ELAPSED="$(( $(date +%s) - START ))s"

if [ "$STATUS" -ne 0 ]; then
  [ -s "$ERR" ] && head -40 "$ERR" >&2
  printf '\nTESTS FAILED (%s): %s passed, %s failed, %s skipped\nLog: %s\n' \
    "$ELAPSED" "$PASSED" "$FAILED" "$SKIPPED" "$LOG" >&2
  exit "$STATUS"
fi

[ "$FAILED" -eq 0 ] || exit 1
if [ "$PASSED" -eq 0 ]; then
  printf '\nFAILED: exit 0 but no test passed — check the -run pattern, or whether the packages have tests.\nLog: %s\n' "$LOG" >&2
  exit 1
fi

# Go can pass a parent even when no requested subtest matched. Use the
# decoded event identity, not a second interpretation of the -run regex.
if [ -n "$REQUIRED_PACKAGE" ]; then
  if ! jq -ne --arg pkg "$REQUIRED_PACKAGE" --arg name "$REQUIRED_TEST" '
    reduce inputs as $event ({passed:false, rejected:false};
      if $event.Package == $pkg and $event.Test == $name then
        if $event.Action == "pass" then .passed = true
        elif $event.Action == "fail" or $event.Action == "skip" then .rejected = true
        else . end
      else . end) | .passed and (.rejected | not)
  ' "$LOG" >/dev/null; then
    printf 'Required test not verified: %s %s\nLog: %s\n' "$REQUIRED_PACKAGE" "$REQUIRED_TEST" "$LOG" >&2
    exit 1
  fi
fi

printf '%s passed, %s skipped in %s\nLog: %s\n' "$PASSED" "$SKIPPED" "$ELAPSED" "$LOG"
