#!/usr/bin/env bash
set -euo pipefail
repo=$(cd "$(dirname "$0")/.." && pwd)
fixture=$(mktemp -d)
trap 'rm -rf "$fixture"' EXIT
cd "$fixture"
mkdir bin scripts tmp
export TMPDIR="$PWD/tmp" KIT_LOG_ROOT="$PWD/tmp/logs" PATH="$PWD/bin:$PATH"
unset KIT_TEST_COMMAND KIT_TEST_LOG_DIR
export KIT_SOURCE_GLOB='*.go'
git init -q
printf 'package sample\n' > sample.go
git add sample.go
git -c user.name=test -c user.email=test@example.org commit -qm base
printf '// change\n' >>sample.go
touch -t 202501010100 sample.go
check() {
  local status=0
  jq -cn --arg cwd "$PWD" --arg session_id "$1" '{cwd:$cwd,session_id:$session_id}' |
    "$repo/hooks/test-gate.sh" 2>message || status=$?
  if [[ $status != "$2" ]]; then echo "$1: expected $2, got $status" >&2; exit 1; fi
}
check inert 0
KIT_TEST_COMMAND='custom test' check custom 2
cp "$repo/plugins/go/templates/scripts/test.sh" scripts/test.sh
chmod +x scripts/test.sh
printf 'not json\n' | "$repo/hooks/test-gate.sh"
mkdir -p "$KIT_LOG_ROOT/test-runs"
echo build > "$KIT_LOG_ROOT/test-runs/build.log"
touch "$KIT_LOG_ROOT/test-runs/go-test.json" "$KIT_LOG_ROOT/test-runs/vvkit-passed.log"
check build 2
check build 0
cat > bin/go <<'SH'
#!/usr/bin/env bash
printf '{"Action":"%s","Package":"sample","Test":"TestSend"}\n' "$ACTION"
[[ "$ACTION" != fail ]]
SH
chmod +x bin/go
for outcome in pass skip fail; do
  ACTION=pass scripts/test.sh >/dev/null
  check "before-$outcome" 0
  status=0
  ACTION="$outcome" scripts/test.sh >/dev/null 2>&1 || status=$?
  if [[ $outcome == pass ]]; then
    [[ $status == 0 ]]
    check pass 0
    touch -t 202401010100 "$KIT_LOG_ROOT/test-runs/vvkit-passed"
    check stale 2
    touch -r sample.go "$KIT_LOG_ROOT/test-runs/vvkit-passed"
    check tie 2
  else
    [[ $status != 0 ]]
    check "$outcome" 2
  fi
done
printf 'Test reminder and Go summary checks passed\n'
