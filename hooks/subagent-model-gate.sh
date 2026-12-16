#!/usr/bin/env bash
# Claude adapter only. Ask for a model on ordinary launches with no selection.
# Leave native definitions, forks, plugin agents and host policy in control.
# This is a prompt for an explicit choice, never proof of the effective model.
set -uo pipefail

[ "${KIT_SUBAGENT_MODEL_GATE:-1}" = "0" ] && exit 0
[ -n "${CLAUDE_CODE_SUBAGENT_MODEL:-}" ] && exit 0
command -v jq >/dev/null 2>&1 || exit 0
payload="$(cat)"

jq -e '
  (.tool_name == "Agent" or .tool_name == "Task") and
  (.tool_input | type == "object") and
  (.tool_input.model == null or .tool_input.model == "") and
  (.tool_input.subagent_type == null or (.tool_input.subagent_type | type == "string"))
' <<<"$payload" >/dev/null 2>&1 || exit 0

agent_type="$(jq -r '.tool_input.subagent_type // "general-purpose"' <<<"$payload" 2>/dev/null)" || exit 0
case "$agent_type" in
  fork|*:*|*/*|""|.|..) exit 0 ;;
esac

# True when the agent definition's frontmatter sets a model.
sets_model() {
  awk '/^---[[:space:]]*$/ { n++; next } n == 1 && /^model:[[:space:]]*[^[:space:]]/ { found = 1 } END { exit !found }' "$1"
}

cwd="$(jq -r '.cwd // empty' <<<"$payload" 2>/dev/null)" || exit 0
for dir in "${cwd:+$cwd/.claude/agents}" "${HOME:+$HOME/.claude/agents}"; do
  [ -n "$dir" ] || continue
  [ -f "$dir/$agent_type.md" ] || continue
  sets_model "$dir/$agent_type.md" && exit 0
  break
done

printf '%s\n' 'No model selected. Check vvkit:choosing-subagent-models and use an available alias for this launch.' >&2
exit 2
