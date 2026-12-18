# 8. Framework integration review

This is a maintainer self-review of the source through `3099bc6`, not independent
release approval. Following [Google's review guidance](https://google.github.io/eng-practices/review/reviewer/looking-for.html),
inspect the design, callers and scope of the whole change, not just individual edits.

## Traces checked against the source

| Entry | Expected path and stopping point |
|---|---|
| [Checkout](../../START.md) without settings | Read the target's instructions and one discipline. No install or automatic escalation. |
| [Exploration](../../framework/disciplines/exploration.md) | Trace one active path. A stale map can be fixed; a violated product requirement is not rewritten as fact. |
| [Implementation](../../framework/workflows/change.md) | Resolve technical unknowns inline. A changed caller contract can require design; a local correction need not produce a plan. Revisit only the decision invalidated by evidence. |
| [Interrupted plan](../../framework/references/executing-a-plan.md) | Recover intent, inspect actual state and reconcile uncertain writes before repeating them. No private history required. |
| [Review](../../framework/disciplines/review.md) | Respect staged-only scope; include relevant new files in local review. Return findings without editing. |
| [Integration](../../framework/disciplines/delivery.md) | Check the actual integrated change. Missing independent review blocks default-branch integration even when an inline check passed. |

See the [independent review record](independent-review.md) for its scope and limits.
