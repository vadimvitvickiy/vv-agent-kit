---
name: vvkit-capturing-decisions
description: "Use when a feature\u2019s behavior or edge cases change, or a decision, correction or rationale would be lost after the session."
---

# Capturing decisions

**Keep current behavior rules near their owner and preserve why they changed.**
Use project artifacts, not conversation history, for facts the next engineer needs.

## Codex runtime

Load referenced skills by reading their SKILL.md. Surveyor, reviewer and runner
skills are role instructions, not registered agent types or enforced tool allowlists.
Use a generic subagent only when delegation is available and permitted; otherwise
perform the role inline. Follow the active session's model, context and permission
rules. User authorization takes precedence over imported workflow approval gates.
Claude hooks and plugin commands are not active in this package. Existing
`.claude/context/` paths refer to project documents, not Codex configuration.

## Maintain the feature note

- Find the existing authoritative description. If another team owns the rule,
  link it rather than copying it. On first substantive feature work without
  one, keep a short note beside the owning code using the project's conventions.
  Respect edit permissions and avoid scaffolding unrelated features.
- Define the terms, current rule and meaningful edge cases in product language.
  Link the checks that demonstrate them. Separate known defects and unanswered
  questions from guarantees. Do not invent history for undocumented behavior.
- Compare the diff with the note. For an intentional change update the rule,
  record the date, reason and prior decision, and update checks together. For
  a fix preserve the rule. For a refactor repair moved references, not history.
- Example: “A retry is the same send. A second deliberate send is a new intent,
  even with identical text.” Link the lost-reply and repeat-send checks. Keep
  the retired payload-matching rule only as history explaining the distinction.
- A fresh reader should be able to predict the edge case, find its check and
  tell which rule applies now. Omit file inventories and commit-by-commit logs.

## Other records

| What | Goes to |
|-|-|
| A decision and its reasoning | The project's decision record — `docs/adr/`, `docs/decisions/`, a `decisions.md`. After `$vvkit-onboard`, `.claude/context/decisions.md` |
| A validated design | Where the project keeps designs. After onboarding, `.claude/context/specs/` |
| A correction about how to work | Durable memory, when the harness has one |
| A plan in flight, scratch, tool state | The session's scratch area — `.agents/` after onboarding — and stays there |

- No decision home in the project: ask before creating one. A new directory is a convention imposed
  on everyone who clones the repo.
- **Promote into the repo it is about.** A design for another project goes to that project's repo.
  Test: would someone cloning this repo need it?

## What earns a record

Record it when the reasoning is not recoverable from the code:

- A choice between viable options, and why this one.
- A constraint not visible from any single file.
- A rejected approach and what ruled it out — the one most needed and least written.
- A correction from the human about how to work.

Do not record what the repo already says: code structure, git history, the project's docs. Asked to
remember something already there, record what was non-obvious about it instead.

## Shape

- One fact per entry: what was decided, **why**, and what it rules out.
- Absolute dates — "last week" is meaningless in six months.
- Link related records. A link to one not written yet marks something worth writing.
- **Deferred work carries a date, a reason, and what brings it back** — "when a second channel
  exists". An old deferral whose trigger never came has expired: delete it or schedule it.

## Recalled records are stale by default

- Before acting on a record that names a file, function or flag, **verify it still exists.**
- Correct factual errors. Mark once-valid choices superseded and link their
  replacements; do not silently erase the rationale or weaken a violated rule.
