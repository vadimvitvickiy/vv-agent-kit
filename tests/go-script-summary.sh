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
printf 'Go summary checks passed\n'
