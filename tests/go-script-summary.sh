#!/usr/bin/env bash
set -euo pipefail
repo=$(cd "$(dirname "$0")/.." && pwd)
fixture=$(mktemp -d)
trap 'rm -rf "$fixture"' EXIT
cd "$fixture"
mkdir bin scripts tmp
export TMPDIR="$PWD/tmp" KIT_LOG_ROOT="$PWD/tmp/logs" PATH="$PWD/bin:$PATH"
cp "$repo/stacks/go/onboarding/scripts/test.sh" scripts/test.sh
cat > bin/go <<'SH'
#!/usr/bin/env bash
if [[ -n ${EVENTS:-} ]]; then
  printf '%s\n' "$EVENTS"
  exit 0
fi
printf '{"Action":"%s","Package":"sample","Test":"TestSend"}\n' "$ACTION"
[[ "$ACTION" != fail ]]
SH
chmod +x bin/go
for outcome in pass skip fail; do
  status=0
  ACTION="$outcome" scripts/test.sh >/dev/null 2>&1 || status=$?
  if [[ $outcome == pass ]]; then
    [[ $status == 0 ]]
  else
    [[ $status != 0 ]]
  fi
done
parent='{"Action":"pass","Package":"sample","Test":"TestSend"}'
child='{"Action":"pass","Package":"sample","Test":"TestSend/retry"}'
check_case() {
  local status=0
  EVENTS="$2" scripts/test.sh --require-pass sample TestSend/retry -run 'TestSend/retry' >result 2>&1 || status=$?
  [[ $status == "$1" ]] || { cat result; exit 1; }
}
check_case 1 "$parent"
check_case 1 "${child/retry/other}"$'\n'"$parent"
check_case 1 "${child/sample/other}"$'\n'"$parent"
check_case 1 "${child/pass/skip}"$'\n'"$parent"
check_case 0 "$child"$'\n'"$parent"
check_case 1 "$child"$'\n'"${child/pass/skip}"$'\n'"$parent"
check_case 1 "$child"$'\n'"$parent"$'\ninvalid'
printf 'Go summary checks passed\n'
