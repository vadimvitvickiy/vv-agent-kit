#!/usr/bin/env bash
set -euo pipefail

repo=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
fixture=$(mktemp -d)
trap 'rm -rf "$fixture"' EXIT
mkdir -p "$fixture/bin" "$fixture/tmp" "$fixture/Fixture.xcodeproj"
cp -R "$repo/stacks/swift/onboarding/scripts" "$fixture/"
cd "$fixture"

export PATH="$fixture/bin:$PATH"
export TMPDIR="$fixture/tmp"
export KIT_SIM=00000000-0000-0000-0000-000000000001
export KIT_LOG_ROOT="$fixture/logs"
unset KIT_DERIVED_DATA
unset KIT_TRUST_BUILD_TOOLS KIT_XCODE_SCM

cat > bin/xcodebuild <<'SH'
#!/usr/bin/env bash
printf '%s\n' "$*" >>calls.log
result_bundle=""
derived_data="$PWD/default-build"
scheme=""
previous=""
for arg; do
  case "$previous" in
    -resultBundlePath) result_bundle="$arg" ;;
    -derivedDataPath) derived_data="$arg" ;;
    -scheme) scheme="$arg" ;;
    -xctestrun) exit 73 ;;
  esac
  case "$arg" in
    -resolvePackageDependencies) exit "${FIXTURE_RESOLVE_STATUS:-0}" ;;
    build|build-for-testing|test|test-without-building|-showBuildSettings) action="$arg" ;;
  esac
  previous="$arg"
done
case "$derived_data" in
  /*) ;;
  *) derived_data="$PWD/$derived_data" ;;
esac
printf 'Scheme %s in %s\n' "$scheme" "$derived_data"
printf 'verbose %s output\n' "$action"
if [ "$action" = "${FIXTURE_FAIL_ACTION:-}" ]; then
  if [ "$action" = test ]; then
    if [ "${FIXTURE_TEST_BUNDLE:-}" = 1 ]; then
      mkdir -p "$result_bundle"
    fi
    printf '✘ Test fixtureTest() recorded an issue at Fixture.swift:10: Expectation failed\n' >&2
  else
    printf 'error: %s fixture failed\n' "$action" >&2
  fi
  exit 65
fi
if [ "$action" = test ]; then
  if [ "${FIXTURE_TEST_BUNDLE:-1}" = 1 ]; then mkdir -p "$result_bundle"; fi
  printf 'Test run with 1 test passed\n'
fi
SH
cat > bin/xcrun <<'SH'
#!/usr/bin/env bash
[ "$1" = xcresulttool ] || exit 0
[ "$#" -eq 6 ] || exit 1
if [ -n "${FIXTURE_SUMMARY:-}" ]; then printf '%s\n' "$FIXTURE_SUMMARY"; exit 0; fi
if [ -z "${FIXTURE_FAIL_ACTION:-}" ]; then
  echo '{"result":"Passed","passedTests":1,"skippedTests":0,"failedTests":0,"totalTestCount":1}'
  exit 0
fi
cat <<'JSON'
{
  "testFailures" : [
    {
      "failureText" : "Expected A, got B",
      "testName" : "fixtureTest()"
    }
  ],
  "title" : "Test - Fixture",
  "totalTestCount" : 1
}
JSON
SH
printf '#!/usr/bin/env bash\ncat\n' > bin/xcbeautify
chmod +x bin/*

run() {
  local expected_status="$1" status=0
  shift
  bash "$@" --scheme Fixture > console.log 2>&1 || status=$?
  if [ "$status" -ne "$expected_status" ]; then
    cat console.log >&2
    printf 'Expected exit %s, got %s\n' "$expected_status" "$status" >&2
    exit 1
  fi
}

contains() {
  grep -Fq -- "$1" "$2" || { printf 'Missing %s in %s\n' "$1" "$2" >&2; exit 1; }
}

omits_verbose_output() {
  if grep -q '^verbose ' console.log; then
    cat console.log >&2
    exit 1
  fi
}

FIXTURE_RESOLVE_STATUS=65 run 65 scripts/build.sh
contains 'Package resolution failed' console.log
[[ ! -e $KIT_LOG_ROOT/.packages-stamp ]]
run 0 scripts/build.sh
[[ $(grep -c -- '-resolvePackageDependencies' calls.log) == 2 ]]
if grep -Eq -- '-skipMacroValidation|-skipPackagePluginValidation|-scmProvider' calls.log; then exit 1; fi
: >calls.log
KIT_TRUST_BUILD_TOOLS=1 KIT_XCODE_SCM=xcode run 0 scripts/build.sh
contains '-resolvePackageDependencies' calls.log
contains ' build' calls.log
if grep -vF -- '-scmProvider xcode -skipMacroValidation -skipPackagePluginValidation' calls.log; then exit 1; fi
contains 'verbose build output' console.log
run 0 scripts/build.sh --summary
omits_verbose_output
contains 'build-logs/Fixture.log' console.log
contains 'verbose build output' "$KIT_LOG_ROOT/build-logs/Fixture.log"

FIXTURE_FAIL_ACTION=build run 65 scripts/build.sh --summary
omits_verbose_output
contains 'error: build fixture failed' console.log

run 0 scripts/test.sh --summary
omits_verbose_output
contains '1 tests passed' console.log
contains 'test-runs/Fixture.log' console.log
contains 'verbose test output' "$KIT_LOG_ROOT/test-runs/Fixture.log"

FIXTURE_FAIL_ACTION='test' run 65 scripts/test.sh --summary
omits_verbose_output
contains 'Fixture.swift:10: Expectation failed' console.log
contains 'preserved in' console.log

FIXTURE_FAIL_ACTION='test' FIXTURE_TEST_BUNDLE=1 run 65 scripts/test.sh --summary
omits_verbose_output
contains 'Expected A, got B' console.log
contains '1 tests)' console.log

FIXTURE_SUMMARY='{"result":"Skipped","totalTestCount":1,"passedTests":0,"failedTests":0,"skippedTests":1}' run 1 scripts/test.sh --summary
contains '0 passed, 1 skipped' console.log
FIXTURE_SUMMARY='{"result":"Passed","totalTestCount":2,"passedTests":1,"failedTests":0,"skippedTests":1}' run 0 scripts/test.sh --summary
contains '1 tests passed, 1 skipped' console.log
FIXTURE_SUMMARY='{"result":"Passed","totalTestCount":0,"passedTests":0,"failedTests":0,"skippedTests":0}' run 1 scripts/test.sh --summary
contains '0 passed' console.log
for invalid in 'not json' '{"totalTestCount":1}' '{"result":"Passed","passedTests":-1,"skippedTests":0,"failedTests":0,"totalTestCount":1}'; do
  FIXTURE_SUMMARY="$invalid" run 1 scripts/test.sh --summary
  contains 'unverified' console.log
done
FIXTURE_TEST_BUNDLE=0 run 1 scripts/test.sh --summary
contains 'unverified' console.log

mkdir -p .build/derived-data/Build/Products
touch .build/derived-data/Build/Products/Fixture_Integration_current.xctestrun
run 0 scripts/test.sh --isolated --summary
contains "Scheme Fixture in $PWD/.build/derived-data" "$KIT_LOG_ROOT/test-runs/Fixture.log"
contains 'verbose test output' "$KIT_LOG_ROOT/test-runs/Fixture.log"

# Preserve the original status even when a failure cannot be archived.
mv "$KIT_LOG_ROOT/test-runs/failures" saved
touch "$KIT_LOG_ROOT/test-runs/failures"
FIXTURE_FAIL_ACTION=test run 65 scripts/test.sh --summary
contains 'Could not archive diagnostics' console.log
if grep -q 'preserved in' console.log; then exit 1; fi

(
  . scripts/lib/common.sh
  kit_sim_list() { printf 'booted A Other\n- B Requested device\n'; }
  [ "$(KIT_SIM='Requested device' kit_sim_udid)" = B ]
  if KIT_SIM=Missing kit_sim_udid; then exit 1; fi
  [ "$(KIT_SIM='' KIT_SIM_PREFERRED='Requested device' kit_sim_udid)" = A ]
)
printf 'Swift script summary, simulator and isolated test checks passed\n'
