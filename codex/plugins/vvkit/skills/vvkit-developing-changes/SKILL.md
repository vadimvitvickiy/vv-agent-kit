---
name: vvkit-developing-changes
description: "Use when implementing or resuming a feature, behavior change, bug fix, refactor or performance improvement in a project."
---

# Engineering a change

**Follow the intended outcome, not a list of activities.** Keep four facts in
view: what must change, what must stay true, how to tell and what was observed.
A sentence is enough for a local correction. For longer work use the project's
existing plan. Do not invent a parallel record.

## Codex runtime

Load referenced skills by reading their SKILL.md. Surveyor, reviewer and runner
skills are role instructions, not registered agent types or enforced tool allowlists.
Delegate only when available and permitted. Inline analysis is not independent
review. Respect session, project and user limits; never override required approvals.
Claude hooks and plugin commands are not active in this package. Existing
`.claude/context/` paths refer to project documents, not Codex configuration.

**Scope:** Answer the requested question. A reference does not authorize edits,
delegation, external actions or integration. Return evidence and limits to the caller.

## Rules that travel with the work

- **Respect project authority.** Start with the target project's `AGENTS.md`
  where present. Read applicable local rules, linked skills and documents for
  the task, and the affected feature's requirements. Follow approved constraints even
  when another design seems preferable. A convention or existing violation
  is not permission to override a rule. If requirements conflict, identify
  the conflict and obtain an authorized decision before dependent work.
- **Respect the request.** Investigate
  technical unknowns yourself. Ask only when the unresolved choice changes a
  product outcome, authority or safety. A design is not permission to implement.
- **Preserve meaning.** At every handoff carry the same scope, affected revision,
  authority and acceptance criteria. A specialist returns the answer, evidence
  and remaining uncertainty, not a second workflow. A lack of evidence cannot
  turn into a pass. Review alone never authorizes edits or integration.
- **Pay for the next decision only.** Follow the relevant link, not every link.
  Reopen a decision when new evidence challenges its basis. Keep unrelated work
  intact. Do not repeat an external action whose outcome is unknown.

## Choose the deliverable

| Requested result | First question and stopping point |
|---|---|
| Assess project practices, onboard or reconcile guidance | Follow project adoption (`$vvkit-adopting-projects`). A report alone never permits edits. |
| Implement or resume | Follow the change workflow at the first unanswered decision. Stop at verified work or a specific gap. |
| Explain a product | Explore (`$vvkit-exploring-a-codebase`) one path from entry to effect. Return the explanation and its limits. |
| Diagnose only | Investigate (`$vvkit-debugging-systematically`) the first divergence. Return the supported cause or missing observation, not a patch. |
| Recommend a design | Design (`$vvkit-designing-changes`) around the affected contracts. Return the recommendation and trade-offs. |
| Plan only | Plan (`$vvkit-planning-changes`) the order, dependencies and final evidence. Do not execute. |
| Review only | Review (`$vvkit-reviewing-code`) the exact requested scope without editing. Return findings and coverage limits. |
| Assess an outcome | Verify (`$vvkit-verifying-changes`) against the requirement. Separate observations from assumptions. |

When a specialty is called during implementation, return to the open decision
with its result. A standalone request instead ends at its own deliverable.

## Project guidance and delivery

- When asked to establish or revise standing instructions, use project guidance (`$vvkit-writing-project-instructions`).
  Keep current product rules and rationale in feature knowledge (`$vvkit-capturing-decisions`).
- For explicit integration work, use delivery (`$vvkit-committing-changes`). If
  histories conflict, reconcile intent (`$vvkit-resolving-conflicts`) before
  checking the integrated result. Delivery does not follow automatically from review.

Before deciding how to change a feature, locate its project rules and current
feature document (`$vvkit-capturing-decisions`). Treat binding requirements as
acceptance criteria. Carry them through handoffs, including when a later
request does not repeat them.

## Enter where the uncertainty is

| Situation | What to establish before changing code |
|---|---|
| Feature or changed requirement | Compare intended and observed behavior. Trace (`$vvkit-exploring-a-codebase`) the real owner and affected consumers if unfamiliar. A defect is not a requirement. |
| Bug | Reproduce and diagnose (`$vvkit-debugging-systematically`) the first divergence. Carry the cause and reproducer into the correction. Skip redesign if the boundary still fits. |
| Refactoring | Name the structural obstacle. Protect observable contracts and change structure in independently checkable steps. Do not silently add functionality. |
| Performance | Measure (`references/runtime-checks.md`) a representative workload before editing. Locate the bottleneck and compare equivalent runs, including correctness and resource trade-offs. |
| Resume | Reconcile the current request, edits, revision and last result with the handoff (`$vvkit-capturing-decisions`). Inspect uncertain effects before retrying. For an interrupted plan, use execution and recovery (`references/executing-a-plan.md`). |

## Decide before editing

1. **Would two reasonable choices produce different user-visible results?**
   Look for the owning requirement. If unresolved, clarify the distinguishing example (`$vvkit-designing-changes`) and pause only dependent work. Otherwise
   proceed within authorization. Work inline unless delegation (`$vvkit-delegating-work`)
   is permitted and useful.
2. **Does the design support the change?** For changes spanning responsibilities,
   use design (`$vvkit-designing-changes`) to establish ownership and required
   contracts before editing. Decide whether to extend or refactor first.
3. **Which observation rules out a plausible wrong result?** Check uncertain
   prerequisites early. Identify failure modes that would look alike and how
   to distinguish them. For dependent changes plan (`$vvkit-planning-changes`)
   around those decisions. Otherwise move directly to the correction.

Scale structure to uncertainty, not file count. A broad rename may be mechanical;
a one-line retention change may need clarification. If a constraint is missed,
supply a counterexample. Retrieve a missing fact; report a missing permission.
Do not change models to solve either. Drop scaffolding once uncertainty clears.

## Implement, check and respond to evidence

- Develop behavior with behavioral tests (`$vvkit-writing-tests`). Close
  diagnostic gaps (`$vvkit-writing-logs`) alongside the feature so a
  failure can be explained. Observe the actual effect independently of logs.
- Inspect the change (`$vvkit-reflecting-on-changes`) and verify (`$vvkit-verifying-changes`)
  the original expectation, preserved contracts and affected callers. Recheck
  after edits. Use platform guidance for platform-specific decisions.
- If evidence is insufficient, obtain the missing observation or report the gap.
  If behavior is wrong, investigate (`$vvkit-debugging-systematically`). Return to
  implementation for a local defect, design for an invalid boundary, or the
  requirement for conflicting intent. Replay the original failure after repair.
- Before review, check the diff against the applicable rules. For each affected
  feature, create or reconcile its document (`$vvkit-capturing-decisions`) in
  the same change. If a boundary, tool or procedure changed, follow the
  affected project guidance (`$vvkit-writing-project-instructions`) links and
  repair stale facts within scope. Repeated exceptions warrant an owner
  decision, not a silent policy change. Do not repeat project onboarding.
- Request independent review (`$vvkit-reviewing-code`) after substantial work
  and before default-branch merges. If unavailable, report it pending. Self-review
  is not independent. Integration requires separate authorization.
- Link affected records in the handoff or report why they could not be updated.
  Do not claim completion with unresolved violations. Report observations and
  remaining uncertainty. Stop at the requested result.

<!-- Generated from framework/; edit the source, not this file. -->
