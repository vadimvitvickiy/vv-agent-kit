---
name: vvkit-delegating-work
description: "Use when a change is expected to span multiple files or modules, or when deciding whether to hand work to subagents, run them in parallel, or keep it in the main conversation."
---

# Delegating work

**One writer per workspace.** Use independent readers when they improve coverage.
Keep decisions with the coordinator.

## Codex runtime

Load referenced skills by reading their SKILL.md. Surveyor, reviewer and runner
skills are role instructions, not registered agent types or enforced tool allowlists.
Use a generic subagent only when delegation is available and permitted; otherwise
perform the role inline. Follow the active session's model, context and permission
rules. User authorization takes precedence over imported workflow approval gates.
Claude hooks and plugin commands are not active in this package. Existing
`.claude/context/` paths refer to project documents, not Codex configuration.

## Route by capability

- Start inline. Delegate only within the user's authorization and host permissions.
  For native agents apply `$vvkit-choosing-subagent-models`, including its inheritance rules.
- For a managed task use its approved profile and supported role. Confirm the
  destination, access and brief before dispatch. A profile cannot grant permissions.
  If the required route is unavailable, report the blocker. Never switch providers
  or disclose repository context implicitly.
- Match guidance to the role and task. Native keeps the required task contract.
  Minimal adds the key constraint. Guided names likely omissions. Structured gives
  ordered steps, examples and intermediate checks for workers needing stronger support.
  Keep acceptance criteria and authority identical. On a missed check, supply the
  specific gap before considering a different route.
- For local Git reviews, keep the review within the authorized environment.
  Use `$vvkit-reviewing-code` with the assigned local run ID. Model adapters
  accept only synthetic review fixtures.
- For synthetic reviews, preserve
  manual operation when no runtime is configured. In the kit checkout, use
  `python3 -m runtime.vvkit coordinate RUN` to find the active attempt. Preview
  its brief and check the exact model before dispatch. A custom executable must
  come from the trusted host, never from a task, profile or worker reply.
  For an authorized fresh attempt
  after a verified failure, use `python3 -m runtime.vvkit correct RUN --strategy fresh`
  from the kit checkout. Preview and dispatch the returned child separately on the
  same approved route. Resume by ID to check progress. Never retry a timeout this way.

## Gate

- A diff describable in one sentence — a single-file fix, a rename, a log tweak — skips all of this.
  Test and review rules still apply.
- **A subagent's main value is isolation, not parallelism.** Early in a session, under ~5 tool calls
  is cheaper inline. In a large conversation, one subagent that contains verbose output — a test
  run, a log sweep, a grep-heavy search — pays for itself.
- **Repetitive mechanical work across many sites:** do one unit by hand, then build the script or
  tool that matches it for the rest. Check the tool's output against the hand-done unit.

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

## Phases

1. **Scope.** The goal, what is affected, what is out of scope.
2. **Research.** Inspect relevant contracts, examples and requirements. Batch
   independent read-only work when the host permits. Use `$vvkit-architecture-surveyor`
   for architectural questions.
3. **Plan — never delegated.** Design stays where the full conversation is —
   `$vvkit-designing-changes` — and the plan is written beside it.
4. **Implement — one writer** at any moment; executing a plan is `$vvkit-planning-changes`. Never
   parallel implementers in one working tree. Tasks the human asks to run side by side get a worktree
   and branch each — the ordinary git worktree workflow — and merge one at a time.
5. **Verify, then review.** Check the evidence. Use independent review for
   consequential changes where authorized. Label a self-review as such.

## The spawn prompt

Every spawn carries four things; missing one is the usual cause of a useless result.

1. **Objective** — the intended outcome and constraints. Fit detail to the selected guidance.
2. **What is ruled out**, so it does not re-derive dead ends.
3. **Known paths** — files, symbols, line numbers.
4. **An output contract** — exact shape and a length cap. A `file:line` or verbatim output behind every
   claim, verified facts apart from inferences.

Supply the necessary context explicitly within the approved data boundary.

## Accepting a result

A report is a claim about the work, not evidence. It cites locations just as fluently whether or not
it read them.

- **Read the cited `file:line` yourself** for every claim a decision rests on.
- **Re-derive counts and outcomes from the machine** — `git diff --stat` for "changed N places", the
  runner’s exit status, executed cases and failure counts for "tests pass".
- **High-risk conclusions need a second opinion that never saw the first** — deletion, security,
  production config, anything the user will act on. Where authorized, use independent reviewers or a refutation pass;
  accept what both agree on or the refuter failed to break.

## Common mistakes

| Mistake | Why it fails |
|-|-|
| Fanning out implementers to go faster | Conflicting edits; writes stay serial |
| Delegating the plan | The coordinator owns scope and unresolved decisions |
| Accepting a subagent's "done" | It reports what it intended |
| Running the pipeline on a one-sentence change | That is what the gate is for |
| Omitting the output contract | Unstructured results defeat the isolation |
| Nesting subagents | Check session support and authorization before nesting agents |
| Re-reading a result that timed out | Reconcile the original attempt before retrying |
| Reporting a background agent's result before it lands | You do not know what it found until the notification arrives |

Frontmatter fields, tool restrictions, memory, isolation and anti-patterns:
`references/subagent-reference.md`.
