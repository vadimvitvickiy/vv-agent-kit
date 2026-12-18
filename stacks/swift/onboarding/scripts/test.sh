#!/usr/bin/env bash
# Run this project's tests.
#
# Usage: scripts/test.sh [--scheme NAME] [--only-testing ID]... [--isolated] [--summary]
# --summary prints the result, failure diagnostics, and the full log path.
#
# KIT_TEST_SCHEME overrides the scheme for tests only, leaving build.sh alone.
set -uo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.." || exit 1
. "$(dirname "${BASH_SOURCE[0]}")/lib/common.sh"

SCHEME=""
ONLY=()
SUMMARY=0
TIMEOUT="${KIT_TEST_TIMEOUT:-900}"

while [ $# -gt 0 ]; do
  case "$1" in
    --scheme)       SCHEME="$2"; shift 2 ;;
    --only-testing) ONLY+=("-only-testing" "$2"); shift 2 ;;
    --isolated)     KIT_DERIVED_DATA="${KIT_DERIVED_DATA:-.build/derived-data}"; export KIT_DERIVED_DATA; shift ;;
    --summary)      SUMMARY=1; shift ;;
    -h|--help)      sed -n '2,13p' "${BASH_SOURCE[0]}"; exit 0 ;;
    *)              kit_die "unknown argument: $1" ;;
  esac
done

START="$(kit_now)"

PROJECT_ARGS=()
while IFS= read -r line; do
  [ -n "$line" ] && PROJECT_ARGS+=("$line")
done < <(kit_project_args)
[ "${#PROJECT_ARGS[@]}" -gt 0 ] || kit_die "no .xcworkspace or .xcodeproj found in $(pwd)"

# The scheme that builds the app is frequently not the scheme that runs the tests.
# Where the suites belong to frameworks rather than the app, the app's own scheme
# has no testables and a run reports "no test bundles available" and 0 tests —
# which looks like a broken script rather than a scheme that was never meant to
# test anything. KIT_TEST_SCHEME names the aggregate without changing what
# build.sh compiles, since building the aggregate pulls in every extension.
[ -n "$SCHEME" ] || SCHEME="${KIT_TEST_SCHEME:-}"
[ -n "$SCHEME" ] || SCHEME="$(kit_scheme "${PROJECT_ARGS[@]}")"
[ -n "$SCHEME" ] || kit_die "could not determine a scheme; pass --scheme NAME"

UDID="$(kit_sim_udid iOS)" || kit_die "requested simulator unavailable: ${KIT_SIM:-iOS}"
[ -n "$UDID" ] || kit_die "no available iOS simulator to run tests on"
kit_boot_async "$UDID"
DESTINATION="platform=iOS Simulator,id=$UDID"

FLAGS=()
if [ -n "${KIT_DERIVED_DATA:-}" ]; then
  FLAGS=(-derivedDataPath "$KIT_DERIVED_DATA")
fi

SAFE="${SCHEME// /_}"
LOG_DIR="${KIT_TEST_LOG_DIR:-$KIT_LOG_ROOT/test-runs}"
LOG="$LOG_DIR/$SAFE.log"
RESULT="$LOG_DIR/$SAFE.xcresult"
mkdir -p "$LOG_DIR" || exit 1
rm -rf "$RESULT" || kit_die "cannot clear stale result: $RESULT"

kit_resolve_packages_if_stale "${PROJECT_ARGS[@]}" -scheme "$SCHEME" ${FLAGS[@]+"${FLAGS[@]}"} || exit $?

# Artifact names are not scheme identities (App and App_Integration overlap).
# Let Xcode select the scheme's current tests, including any filters.
printf 'Testing %s on %s\n' "$SCHEME" "$UDID"
KIT_XCODE_SUMMARY="$SUMMARY" kit_run_logged "$LOG" \
  kit_xcodebuild "$TIMEOUT" \
    "${PROJECT_ARGS[@]}" -scheme "$SCHEME" -destination "$DESTINATION" \
    ${FLAGS[@]+"${FLAGS[@]}"} -resultBundlePath "$RESULT" \
    ${ONLY[@]+"${ONLY[@]}"} test
STATUS=$?

# The result bundle is the only authoritative count. Every log-derived number is
# a heuristic over text that changes shape with the runner, the formatter, and
# the number of bundles in the run — a scheme with two test targets prints one
# summary line per target, and there is no reliable way to tell those apart from
# a per-suite line by grepping.
TEST_SUMMARY=""
if [ -d "$RESULT" ]; then
  TEST_SUMMARY="$(xcrun xcresulttool get test-results summary --path "$RESULT" 2>/dev/null)" || TEST_SUMMARY=""
fi
TOTAL="$(jq -r '.totalTestCount // empty' <<< "$TEST_SUMMARY" 2>/dev/null)" || TOTAL=""

ELAPSED="$(kit_elapsed "$(( $(kit_now) - START ))")"

if [ "$STATUS" -ne 0 ]; then
  # Both the log and the result bundle are overwritten on the next run, so an
  # intermittent failure is otherwise unattributable. Preserve it now.
  printf '\nTESTS FAILED (%s, %s tests)\n' "$ELAPSED" "${TOTAL:-unknown}" >&2
  if mkdir -p "$LOG_DIR/failures" && KEEP="$(mktemp -d "$LOG_DIR/failures/$SAFE.XXXXXX")"; then
    for artifact in "$LOG" "$RESULT"; do
      if [ -e "$artifact" ] && cp -R "$artifact" "$KEEP/"; then
        printf '%s preserved in %s\n' "${artifact##*/}" "$KEEP" >&2
      else
        kit_warn "Missing or not archived: $artifact"
      fi
    done
  else
    kit_warn "Could not archive diagnostics; check $LOG and $RESULT before rerunning"
  fi
  DIAGNOSTICS="$(grep -E '^[[:space:]]*"failureText"[[:space:]]*:' <<< "$TEST_SUMMARY" | head -20)"
  if [ -n "$DIAGNOSTICS" ]; then
    printf '%s\n' "$DIAGNOSTICS" >&2
  elif [ "$SUMMARY" -eq 1 ]; then
    kit_log_errors "$LOG"
  fi
  exit "$STATUS"
fi

# A successful command can select no tests or skip the entire selection.
# Parse only the top-level summary. Raw logs can repeat or omit suites.
if ! COUNTS="$(jq -ers '
  select(length == 1) | .[0] |
  select(all(.totalTestCount, .passedTests, .skippedTests, .failedTests;
    type == "number" and . >= 0 and . == floor)) |
  select(.passedTests + .skippedTests + .failedTests <= .totalTestCount) |
  [.passedTests, .skippedTests, .failedTests, .result] | @tsv
' <<< "$TEST_SUMMARY")"; then
  printf '\nTests unverified: need jq and a valid xcresulttool test-results summary.\nLog: %s\n' "$LOG" >&2
  exit 1
fi
IFS=$'\t' read -r PASSED SKIPPED FAILED OUTCOME <<< "$COUNTS"
if [ "$FAILED" != 0 ] || [ "$PASSED" = 0 ] || [ "$OUTCOME" != Passed ]; then
  printf '\nFAILED: %s passed, %s skipped, %s failed (%s). Check the scheme or filter.\nLog: %s\n' \
    "$PASSED" "$SKIPPED" "$FAILED" "$OUTCOME" "$LOG" >&2
  exit 1
fi

printf '\n%s tests passed, %s skipped in %s\n' "$PASSED" "$SKIPPED" "$ELAPSED"
printf 'Log: %s\n' "$LOG"
