---
name: vvkit-developing-changes
description: "Use when implementing or resuming a feature, behavior change, bug fix, refactor or performance improvement in a project."
---

# Developing changes

**Carry one thread through the work: what must change, what must stay true,
how to tell, and what you observed.** Keep it inline for a small fix. Use the
existing plan for longer work. Follow only the links needed for the current
decision. The request sets the scope. A specialist answers a question; it
does not start a second workflow. Carry the answer and any remaining
uncertainty back to the caller. Preserve the requested scope, permissions,
revision and acceptance criteria at every handoff. A specialist cannot expand
its authority or turn missing evidence into a pass. Revisit an earlier decision only if new evidence
changes it. A stand-alone review or investigation ends with its findings.

## Codex runtime

Load referenced skills by reading their SKILL.md. Surveyor, reviewer and runner
skills are role instructions, not registered agent types or enforced tool allowlists.
Delegate only when available and permitted. Inline analysis is not independent
review. Respect session, project and user limits; never override required approvals.
Claude hooks and plugin commands are not active in this package. Existing
`.claude/context/` paths refer to project documents, not Codex configuration.

## Start at the requested outcome

- **Feature:** compare current and intended behavior. For an unfamiliar path,
  use `$vvkit-exploring-a-codebase` to find the entry point, owner and consumers.
- **Bug:** start with `$vvkit-debugging-systematically`. Carry the reproduction
  and cause into the fix. If the boundary still fits, skip redesign.
- **Refactor:** name the obstacle and protect observable behavior before
  changing structure. Do not silently add functionality.
- **Performance:** measure a representative workload first. Locate the bottleneck
  and repeat the same measurement after the change, checking correctness too.
- **Resume:** check the request, actual edits and last relevant result. Continue
  at the first unanswered question. Reconcile uncertain effects before retrying.
  For an interrupted plan, use the resume guidance in `$vvkit-planning-changes`.
  For a handoff, separate progress from intent with `$vvkit-capturing-decisions`.

Explanation, investigation, design, plan and review requests alone do not
permit implementation. Answer at the requested scope and stop.

## Scale the help, not the standard

- Known owner and one observable correction: work inline. A change across
  many files may still be one mechanical decision.
- Competing contracts or dependent changes: make the boundary and order
  explicit. One line changing data retention can warrant product clarification.
- If a contributor misses a constraint, supply a counterexample and narrow
  the next decision. If the source is missing, retrieve it. If access is
  missing, report the limit. Changing models will not repair either gap.
- Drop extra scaffolding once the uncertainty clears. The same outcome,
  authority limits and independent review requirements apply throughout.

## Decide before editing

1. Investigate technical unknowns yourself. If materially different product
   outcomes remain possible, use `$vvkit-designing-changes` to clarify the
   deciding example. Honor explicit approvals and access limits. Otherwise
   proceed within the request; work inline unless delegation is authorized.
2. Can the existing owner support the change without breaking callers or
   duplicating policy? For a boundary decision use **Extend or refactor?** in
   `$vvkit-designing-changes`. Verify any prerequisite before adding the feature.
3. Choose an observation that would distinguish success from a plausible
   mistake. Check uncertain prerequisites early and decide how to distinguish
   likely causes of failure. For dependent changes without a plan, carry this
   into `$vvkit-planning-changes`. Otherwise continue the next unfinished task.
   For a local fix, go directly from the reproduction to the correction.

## Implement, check and respond to evidence

- Build the change with `$vvkit-writing-tests` for behavior. If failures would
  look alike, use `$vvkit-writing-logs` to close diagnostic gaps as you develop.
- Inspect your changes with `$vvkit-reflecting-on-changes`. Use
  `$vvkit-verifying-changes` to compare the finished result with the original
  expectation, including affected callers. Recheck after edits.
- A mismatch goes back to `$vvkit-debugging-systematically`. If the cause
  invalidates a boundary, revisit design. If evidence is missing, obtain the
  distinguishing observation or report the gap. Do not weaken the criterion.
- Use `$vvkit-reviewing-code` to request independent review after substantial
  work and before default-branch merges. If unavailable, report it pending;
  self-review is not independent. Review does not authorize integration.
- Reconcile the owning feature note with `$vvkit-capturing-decisions`. Report
  what changed, what was observed and what remains uncertain. Stop at the
  requested deliverable.
