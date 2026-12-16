#!/usr/bin/env bash
# Stop reminder, once per session in opted-in projects. Only the latest
# completed, nonempty success can suppress it. The verifier still checks scope.
#
# Configuration:
#   KIT_TEST_COMMAND   explicit test command; overrides scripts/test.sh
#   KIT_SOURCE_GLOB    pathspec for source files         (default: every file but *.md, *.txt)
#   KIT_TEST_LOG_DIR   directory containing vvkit-result.json (default .agents/state/test-runs)
#
# Fail-open: anything unexpected exits 0 so a bug here can never wedge a session.
set -uo pipefail

command -v jq >/dev/null 2>&1 || exit 0
payload="$(cat)"

# A Stop hook that blocks re-enters Stop when the follow-up turn ends. Bail then.
jq -e '.stop_hook_active == true' >/dev/null 2>&1 <<<"$payload" && exit 0

session="$(jq -r '.session_id // "unknown"' <<<"$payload" 2>/dev/null)" || exit 0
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

log_dir="${KIT_TEST_LOG_DIR:-.agents/state/test-runs}"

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
  local value
  if value=$(stat -f %m "$1" 2>/dev/null); then
    printf '%s\n' "$value"
  else
    stat -c %Y "$1" 2>/dev/null
  fi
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
  # Deleted paths have no reliable mtime. Prompt once for explicit verification.
  if [ ! -f "$f" ]; then newest_change=$(date +%s); break; fi
  m="$(mtime "$f")" || continue
  [ -n "$m" ] || continue
  [ "$m" -gt "$newest_change" ] && newest_change="$m"
done <<<"$changed"
[ "$newest_change" -gt 0 ] || exit 0

# A build log, a failed run and an empty filter can all have fresh timestamps.
# Compare the start time, so edits during a long test run still trigger review.
receipt="$log_dir/vvkit-result.json"
if [ -f "$receipt" ] && jq -es --argjson changed "$newest_change" '
    def integer: type == "number" and floor == .;
    length == 1 and (.[0] |
      .exit == 0 and .failed == 0 and (.passed | integer and . > 0) and
      (.started | integer and . > $changed and . <= now))
  ' "$receipt" >/dev/null 2>&1; then
  exit 0
fi

: >"$sentinel"
count="$(printf '%s\n' "$changed" | grep -c .)"

recent="$(head -10 <<<"$changed")"

{
  printf 'Test gate: %s changed file(s) without a confirmed nonempty passing run.\n\n' "$count"
  printf '%s\n' "$recent" | sed 's/^/  /'
  printf '\nRun `%s`, or state explicitly which exemption applies\n' "$test_cmd"
  printf '(see vvkit:writing-tests — generated code, pure layout, renames).\n'
  printf 'This gate fires once per session — it will not block you again.\n'
} >&2
exit 2
