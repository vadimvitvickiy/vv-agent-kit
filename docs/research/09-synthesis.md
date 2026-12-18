# 9. Implementation sequence and decision gates

**Answer:** implement one demonstrated gap per reviewable change, not one
new skill per research paper. Keep [the charter](../../ENGINEERING.md) as the
product goal. These findings are design input, not runtime instructions.

Research snapshot: 18 December 2026, `9a0ad6d` (shipped baseline `1facbff`).
The sources linked in each chapter were consulted for the specific claims
there. Design guidance is distinct from controlled studies. Only the two
local probes in chapter 5 measured kit behavior; the agent trials, application
scenarios and workload comparisons are proposed, not completed.

## Reading order

1. [Current kit and host audit](01-kit-audit.md)
2. [Understanding existing products](02-product-comprehension.md)
3. [Living requirements and history](03-living-requirements.md)
4. [Architecture and preparatory refactoring](04-architecture-refactoring.md)
5. [Behavioral tests and false success](05-behavioral-tests.md)
6. [Diagnostics during development](06-development-diagnostics.md)
7. [Running-system validation and repair](07-runtime-validation.md)
8. [Agent effectiveness and cost](08-agent-evaluation.md)

## Implementation order

The [workflow design](../engineering-workflow.md) takes priority over the
original experiment order. Start with the engineering decisions agents face,
not a benchmark or a runner migration. Each increment gets a focused check.

| Order | Change | Evidence to inspect |
|---|---|---|
| 1. Connect the workflow | Give change requests one shared entry. Align design, planning and execution on autonomy and explicit permissions. | A clear feature proceeds, a real ambiguity gets a question, design-only work stops. No forced delegation. Check source and generated instructions. |
| 2. Understand the product | Separate observed facts from intended behavior in exploration and decision capture. | Correct a stale map without erasing a violated requirement. A fresh reader recovers the current rule and its rationale. |
| 3. Decide whether to refactor | Connect ownership evidence to design and review. | Compare account isolation with a display filter. Protect existing callers without rewarding unnecessary restructuring. |
| 4. Build for verification | Connect final checks to behavioral testing, logging and tracing during development. | Use the [retry example](05-behavioral-tests.md) when relevant. Distinguish two causes with safe diagnostics, not a mock echo. |
| 5. Validate and repair | Route failed observations back to investigation or design. | Compare planned and actual outcomes. Keep functional, performance and recovery claims separate. No extra load test for a local fix. |
| 6. Correct supporting tools | Address Swift skipped counts and reminder semantics as separate fixes. | Check real summary formats and legacy runner behavior. Preserve opt-in and fail-open hook behavior. Until fixed, inspect actual outcomes, not total counts or hook silence. |

Keep [paired product evaluation](08-agent-evaluation.md) deferred per the
[charter](../../ENGINEERING.md#current-priority-finish-the-kit). Keep edits reviewable,
follow the [development loop](../../CLAUDE.md#development-loop) and obtain
independent review before integration. No runtime, scheduler or benchmark
infrastructure is required.
