# Change an existing product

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
   Look for the owning requirement. If unresolved, [clarify the distinguishing example](../disciplines/design.md) and pause only dependent work. Otherwise
   proceed within authorization. Work inline unless [delegation](../disciplines/delegation.md)
   is permitted and useful.
2. **Can the owner extend this without breaking callers or duplicating policy?**
   When connecting layers or changing ownership, use [design](../disciplines/design.md)
   to trace the decisions across boundaries. If the owner cannot extend safely,
   protect existing behavior, decompose only the obstruction and verify
   preservation before adding the feature. A presentation filter need not
   change storage; account isolation may require changing who owns the cache.
   If there is no local precedent, establish owners, lifetimes and dependencies
   first. State which consumer must remain unaffected by a plausible change.
   Do not begin a cross-boundary implementation with those decisions implicit.
3. **Which observation rules out a plausible wrong result?** Check uncertain
   prerequisites early. Identify failure modes that would look alike and how
   to distinguish them. For dependent changes [plan](../disciplines/planning.md)
   around those decisions. Otherwise move directly to the correction.

Scale structure to uncertainty, not file count. A broad rename may be mechanical;
a one-line retention change may need clarification. If a constraint is missed,
supply a counterexample. Retrieve a missing fact; report a missing permission.
Do not change models to solve either. Drop scaffolding once uncertainty clears.

## Implement, check and respond to evidence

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
- Before calling cross-boundary work complete, show where the intended
  separation and existing contracts survived in code. If failures can look
  like success, exercise one and inspect the distinguishing diagnostic.
  Record non-obvious guarantees and their rationale in the feature's durable
  knowledge, not only in the final answer. Correct omissions within scope;
  report blocked checks or edits as gaps even when all tests pass.
- Request [independent review](../disciplines/review.md) after substantial work
  and before default-branch merges. If unavailable, report it pending. Self-review
  is not independent. Integration requires separate authorization.
- Reconcile [feature knowledge](../disciplines/knowledge.md) with the approved
  change. Report what changed, what was observed and what remains uncertain.
  Stop at the requested result.
