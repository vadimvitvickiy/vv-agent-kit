# Change an existing product

Before deciding how to change a feature, locate its project rules and current
[feature document](../disciplines/knowledge.md). Treat binding requirements as
acceptance criteria. Carry them through handoffs, including when a later
request does not repeat them. Follow the project's linked architecture for
this scope before choosing an implementation. Identify which responsibilities,
dependency directions and exceptions constrain the change. A neighboring
implementation is not permission to violate them.

## Enter where the uncertainty is

| Situation | What to establish before changing code |
|---|---|
| Feature or changed requirement | Compare intended and observed behavior. [Trace](../disciplines/exploration.md) the real owner and affected consumers if unfamiliar. A defect is not a requirement. |
| Bug | [Reproduce and diagnose](../disciplines/diagnosis.md) the first divergence. Carry the cause and reproducer into the correction. Skip redesign if the boundary still fits. |
| Refactoring | Name the structural obstacle. Protect observable contracts and change structure in independently checkable steps. Do not silently add functionality. |
| Performance | [Measure](../references/runtime-checks.md) a representative workload before editing. Locate the bottleneck and compare equivalent runs, including correctness and resource trade-offs. |
| Resume | Reconcile the current request, edits, revision and last result with the [handoff](../disciplines/knowledge.md). Inspect uncertain effects before retrying. For an interrupted plan, use [execution and recovery](../references/executing-a-plan.md). |

## Decide before editing

1. **Would two reasonable choices produce different user-visible results?**
   Look for the owning requirement. For disputed legacy behavior, [trace the decision](../roles/requirements-investigator.md). If unresolved, [clarify the distinguishing example](../disciplines/design.md) and pause only dependent work. Otherwise
   proceed within authorization. Work inline unless [delegation](../disciplines/delegation.md)
   is permitted and useful.
2. **Does the design support the change?** For changes spanning responsibilities,
   use [design](../disciplines/design.md) to establish ownership and required
   contracts before editing. Decide whether to extend or refactor first.
3. **Which observation rules out a plausible wrong result?** Derive it from
   the [behavioral contract](../disciplines/knowledge.md#behavioral-contract),
   not the proposed solution. For a running outcome, [check the route](../disciplines/verification.md#find-a-runnable-observation) early. Identify
   failure modes that would look alike and how to distinguish them. For dependent changes [plan](../disciplines/planning.md)
   around those decisions. Otherwise move directly to the correction.

Scale structure to uncertainty, not file count. A broad rename may be mechanical;
a one-line retention change may need clarification. If a constraint is missed,
supply a counterexample. Retrieve a missing fact; report a missing permission.
Do not change models to solve either. Drop scaffolding once uncertainty clears.

## Implement, check and respond to evidence

- Implement within those boundaries. If an approved architectural decision
  changes, update its [project authority](../disciplines/project-guidance.md)
  and rationale with the change. Never relax a rule just to fit the patch.
- Develop behavior with [behavioral tests](../disciplines/testing.md). Close
  [diagnostic gaps](../disciplines/observability.md) alongside the feature so a
  failure can be explained. Observe the actual effect independently of logs.
- [Inspect the change](../disciplines/self-review.md) and [verify](../disciplines/verification.md)
  the original expectation, preserved contracts and affected callers. Recheck
  after edits. Use platform guidance for platform-specific decisions.
- If evidence is insufficient, obtain the missing observation or report the gap.
  If behavior is wrong, [investigate](../disciplines/diagnosis.md). Return to
  implementation for a local defect, design for an invalid boundary, or the
  requirement for conflicting intent. Replay the original failure after repair.
- Before review, check the diff against the applicable rules. For each affected
  feature, [create or reconcile its document](../disciplines/knowledge.md) in
  the same change. [Maintain the project contract](../disciplines/project-guidance.md#maintain-the-contract-with-the-change):
  check affected rules, procedures, examples and incoming links even when
  the starting diff is code only. Verify the corrected route. Report any
  blocked update; do not repeat onboarding or rewrite unrelated guidance.
- Request [independent review](../disciplines/review.md) after substantial work
  and before default-branch merges. If unavailable, report it pending. Self-review
  is not independent. Integration requires separate authorization.
- [Qualify each consequential claim](../disciplines/verification.md#qualify-the-evidence)
  against current observations. Link affected records in the handoff or report
  why they could not be updated.
  Do not claim completion with unresolved violations. Report observations and
  remaining uncertainty. Stop at the requested result.
