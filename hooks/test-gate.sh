#!/usr/bin/env bash
# Stop — one opt-in reminder per session, never proof of coverage. Enable
# with an executable scripts/test.sh or KIT_TEST_COMMAND. The test scripts
# publish a start-time marker only after a nonempty successful run. Legacy
# runs without that marker may need to be acknowledged manually.
#
# Configuration:
#   KIT_TEST_COMMAND   explicit test command; overrides scripts/test.sh
#   KIT_SOURCE_GLOB    pathspec for source files         (default: every file but *.md, *.txt)
#   KIT_TEST_LOG_DIR   marker directory (default $KIT_LOG_ROOT/test-runs)
#
# Fail-open: anything unexpected exits 0 so a bug here can never wedge a session.
set -uo pipefail

command -v jq >/dev/null 2>&1 || exit 0
payload="$(cat)"

# A Stop hook that blocks re-enters Stop when the follow-up turn ends. Bail then.
jq -e '.stop_hook_active == true' >/dev/null 2>&1 <<<"$payload" && exit 0

session="$(jq -er '.session_id | strings | select(test("^[a-zA-Z0-9._-]+$"))' <<<"$payload" 2>/dev/null)" || exit 0
cwd="$(jq -r '.cwd // empty' <<<"$payload" 2>/dev/null)" || exit 0
[ -n "$cwd" ] || exit 0
cd "$cwd" 2>/dev/null || exit 0
git rev-parse --git-dir >/dev/null 2>&1 || exit 0

# Opt-in check happens after the cd, so scripts/test.sh is resolved in the
# project, not wherever the hook was launched from.
if [ -n "${KIT_TEST_COMMAND:-}" ]; then
  test_cmd="$KIT_TEST_COMMAND"
elif [ -x scripts/test.sh ]; then
  test_cmd="scripts/test.sh"
else
  exit 0
fi

log_dir="${KIT_TEST_LOG_DIR:-${KIT_LOG_ROOT:-.agents/state}/test-runs}"

# The pathspecs ride in the positional parameters: macOS still ships bash 3.2,
# where an empty array under `set -u` errors. With no glob configured, every
# file counts except prose and the run logs themselves — a default naming one
# language leaves the gate silently inert in every other.
if [ -n "${KIT_SOURCE_GLOB:-}" ]; then
  set -- "$KIT_SOURCE_GLOB"
else
  set -- . ':(exclude)*.md' ':(exclude)*.txt'
  # An absolute path outside the repo is a fatal pathspec, and already excluded.
  case "$log_dir" in
    /*) ;;
    *) set -- "$@" ":(exclude)$log_dir" ;;
  esac
fi

sentinel="${TMPDIR:-/tmp}/kit-test-gate-${session}"
[ -e "$sentinel" ] && exit 0

# BSD and GNU stat disagree on the mtime flag.
mtime() {
  stat -c %Y "$1" 2>/dev/null || stat -f %m "$1" 2>/dev/null
}

changed="$(
  {
    git diff --name-only HEAD -- "$@"
    git ls-files --others --exclude-standard -- "$@"
  } 2>/dev/null | sort -u
)"
[ -n "$changed" ] || exit 0

newest_change=0
while IFS= read -r f; do
  [ -f "$f" ] || continue
  m="$(mtime "$f")" || continue
  [ -n "$m" ] || continue
  [ "$m" -gt "$newest_change" ] && newest_change="$m"
done <<<"$changed"
[ "$newest_change" -gt 0 ] || exit 0

newest_test=0
marker="$log_dir/vvkit-passed"
if [ -f "$marker" ] && [ ! -L "$marker" ]; then
  newest_test="$(mtime "$marker")" || exit 0
fi
# Second-resolution ties cannot establish whether a file changed mid-run.
[ "$newest_test" -gt "$newest_change" ] && exit 0

(set -C; : >"$sentinel") 2>/dev/null || exit 0
count="$(printf '%s\n' "$changed" | grep -c .)"

# Only files touched since the last test run are actionable; a long-lived branch
# can carry a hundred others, and listing them all floods the context.
recent="$(
  while IFS= read -r f; do
    [ -f "$f" ] || continue
    m="$(mtime "$f")" || continue
    [ -n "$m" ] || continue
    [ "$m" -ge "$newest_test" ] && printf '%s\n' "$f"
  done <<<"$changed" | head -10
)"

{
  printf 'Test gate: %s changed file(s); no newer passing-run marker.\n\n' "$count"
  printf '%s\n' "$recent" | sed 's/^/  /'
  printf '\nRun `%s`, report an existing result or explain the gap\n' "$test_cmd"
  printf '(older or custom scripts may not write vvkit-passed).\n'
  printf 'This gate fires once per session — it will not block you again.\n'
} >&2
exit 2
