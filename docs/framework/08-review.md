# 8. Framework integration review

This is a maintainer self-review of the source through `3099bc6`, not independent
release approval. Following [Google's review guidance](https://google.github.io/eng-practices/review/reviewer/looking-for.html),
inspect the design, callers and scope of the whole change, not just individual edits.

## Traces checked against the source

| Entry | Expected path and stopping point |
|---|---|
| [Checkout](../../START.md) without settings | Read the target's instructions and one discipline. No install or automatic escalation. |
| [Exploration](../../skills/exploring-a-codebase/SKILL.md) | Trace one active path. A stale map can be fixed; a violated product requirement is not rewritten as fact. |
| [Implementation](../../skills/developing-changes/SKILL.md) | Resolve technical unknowns inline. A changed caller contract can require design; a local correction need not produce a plan. Revisit only the decision invalidated by evidence. |
| [Interrupted plan](../../skills/planning-changes/references/executing-a-plan.md) | Recover intent, inspect actual state and reconcile uncertain writes before repeating them. No private history required. |
| [Review](../../commands/review.md) | Respect staged-only scope; include relevant new files in local review. Return findings without editing. |
| [Integration](../../commands/merge.md) | Check the actual integrated change. Missing independent review blocks default-branch integration even when an inline check passed. |

## Resolution and limits

The original catalog duplicated routing, the chooser enforced model tiers, and
an adapter allowed imported approvals to be bypassed. The workflow now owns
progression, handoffs respect host limits, and optional adapters cannot grant
additional authority. The model gate and project permission preset are removed.
No runtime or host index is necessary. A reader still needs access to a trusted
checkout or a matching installed package; plain files do not guarantee discovery.

Source validation and generated package parity passed. All 31 distinct generated
skill references resolved in the two-package inventory. The optional Swift pack
is not assumed present in standalone use. Negative validator fixtures still
produce ten violations. The existing runner and reminder checks passed.
These are structural and focused regression checks, not a model comparison.

**Release boundary:** independent review of the final diff, merge and a check of
the published versions remain separate. Existing marketplace users do not get a
feature branch automatically. No downstream settings were migrated. The deferred
UI/API exercise needs its own user brief, not additional framework machinery.
