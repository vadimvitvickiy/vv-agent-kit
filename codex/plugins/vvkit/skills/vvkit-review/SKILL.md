---
name: vvkit-review
description: "Use when reviewing a local diff, a branch or an assigned review run."
---

Review changed code and report findings.

Apply `$vvkit-reviewing-code` to the requested scope.

## Codex runtime

Load referenced skills by reading their SKILL.md. Surveyor, reviewer and runner
skills are role instructions, not registered agent types or enforced tool allowlists.
Use a generic subagent only when delegation is available and permitted; otherwise
perform the role inline. Follow the active session's model, context and permission
rules. User authorization takes precedence over imported workflow approval gates.
Claude hooks and plugin commands are not active in this package. Existing
`.claude/context/` paths refer to project documents, not Codex configuration.

For an assigned local run, follow the local review protocol in
`$vvkit-reviewing-code` and return the output for the assigned role.
The manual procedure below applies only without a managed run.

## 1. Resolve the target

| Argument | Diff |
|-|-|
| none | `git diff HEAD` — uncommitted work |
| `--staged` | `git diff --cached` |
| a branch name | `git diff $(git merge-base HEAD <branch>)..HEAD` |
| a path | `git diff HEAD -- <path>` |

For local and path reviews, inspect staged and unstaged changes separately and
include untracked files in scope using `git ls-files --others --exclude-standard`.
Respect explicit branch and staged-only boundaries. Stop when the requested scope
is empty. Never expand it to the entire repository.

## 2. Review within the available capabilities

Cover every language in scope. Use any matching installed stack guidance
that applies to the project, such as `$vvkit-swift-swift-reviewer` for Swift
where that pack is active. Review inline unless delegation is useful
and authorized. For delegation, apply `$vvkit-delegating-work` and supply
the scoped changes, intended behavior and evidence requirements. Keep
private inputs within their approved boundary.

## 3. Report

Check the evidence and report findings under `$vvkit-reviewing-code`.
Distinguish blocking issues from optional suggestions.
