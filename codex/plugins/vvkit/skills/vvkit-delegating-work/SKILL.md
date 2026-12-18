---
name: vvkit-delegating-work
description: "Use when considering an authorized handoff, briefing a worker or assessing returned work."
---

# Delegating work

**Scope:** Answer the requested question. A reference does not authorize edits,
delegation, external actions or integration. Return evidence and limits to the caller.

## Codex runtime

Load referenced skills by reading their SKILL.md. Surveyor, reviewer and runner
skills are role instructions, not registered agent types or enforced tool allowlists.
Delegate only when available and permitted. Inline analysis is not independent
review. Respect session, project and user limits; never override required approvals.
Claude hooks and plugin commands are not active in this package. Existing
`.claude/context/` paths refer to project documents, not Codex configuration.

**Keep one writer per workspace.** Stay inline unless delegation is permitted
and independent investigation or isolation of verbose output merits a handoff.
File count alone is not a reason to delegate. No worker inherits extra authority.

For repetitive edits, do one unit by hand, then build a tool and check its
output against that unit before applying it elsewhere.

## Single writer is not fresh writer

- **Single writer** is concurrency: never two agents editing at once.
- **Fresh writer per task** is context: deliberately discarding context between units.

| A fresh writer per task wins | One writer holding full context wins |
|-|-|
| Tasks are mechanically independent | Tasks must be **consistent with each other** |
| Verbose tool output would flood context | Judgment built up earlier still applies |
| The brief is cheaper to write than the output | Writing the brief ≈ writing the output |
| Accumulated drift is the risk | Cold-start divergence is the risk |

- The third row decides most cases. A brief that must say what to keep, strip, and how it reads beside
  its neighbours is already the work. **Never delegate understanding.**
- Coherent work split across cold starts produces N variants that each restate shared context, then
  drift.

## Scope the handoff

- Give readers independent questions, such as ownership of a boundary or
  compatibility of a contract. Investigate related failures together.
- Keep product decisions with the main conversation. Check actual permissions,
  context inheritance, workspace and budget before launching. Use the host’s
  model policy. Narrow a missed decision or supply a missing fact before
  retrying. Do not assume a model change grants access or independence.
- Check the result against the original criteria. Return to the unresolved
  decision, not a separate design or approval process. Use review (`$vvkit-reviewing-code`)
  for independent review.

## The spawn prompt

Every spawn carries four things; missing one is the usual cause of a useless result.

1. **Objective** — the question, not the procedure. Over-prescribed steps yield shallow work.
2. **What is ruled out**, so it does not re-derive dead ends.
3. **Known paths** — files, symbols, line numbers.
4. **An output contract** — exact shape and a length cap. A `file:line` or verbatim output behind every
   claim, verified facts apart from inferences.

Check what context is inherited. Give a fresh reader the necessary facts, not the preferred answer.

## Accepting a result

A report is a claim about the work, not evidence. It cites locations just as fluently whether or not
it read them.

- **Read the cited `file:line` yourself** for every claim a decision rests on.
- **Verify the same claim as for inline work.** For tests, match the revision,
  suite, target and filters to the request. Require a successful exit, actual
  passes, no failures and execution of each required case. A skipped case,
  empty selection or missing counts cannot establish it. Use the runner's
  evidence or recheck within permission; label unsupported claims unverified.
- Challenge consequential conclusions with independent evidence, not a vote.
  Preserve required approvals. If an independent reviewer is needed but not
  available or authorized, leave review pending rather than self-certifying.

## Common mistakes

| Mistake | Why it fails |
|-|-|
| Fanning out implementers to go faster | Conflicting edits; writes stay serial |
| Delegating the plan | The planner needs the full conversation |
| Accepting a subagent's "done" | It reports what it intended |
| Delegating just because multiple files changed | The same decision may need one context |
| Omitting the output contract | Unstructured results defeat the isolation |
| Nesting subagents | Keep ownership with the caller; never assume nested launch permissions |
| Re-reading a result that timed out | It can double-count or truncate. Reconcile any side effects before retrying |
| Reporting a background agent's result before it lands | You do not know what it found until the notification arrives |

For host-specific mechanics see `references/subagent-reference.md`.

<!-- Generated from framework/; edit the source, not this file. -->
