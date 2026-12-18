# 1. What actually needs to change?

**Finding:** start with conflicts in the instructions already shipped. Adding
another general engineering guide would give the agent two answers, not one.
This is a source audit at `1facbff` (unchanged shipped content at `9a0ad6d`),
not a claim about how often an agent follows any instruction.

## Follow one request through the kit

Suppose a product owner specifies which cached results a second account may
see. They authorize the change but name no files. No delegation is available.

| Stage | Useful behavior to keep | Conflict or gap |
|---|---|---|
| [Discovery](../../framework/disciplines/exploration.md) | Verify maps with live search and history. | “The code wins” could erase the isolation rule when the cache violates it. |
| [Design](../../framework/disciplines/design.md) | Inspect before asking; test assumptions. | The exception for explicit requests coexists with distinct approvals for design, plan and code. Background survey is expected beyond one-sentence changes. |
| [Planning](../../framework/disciplines/planning.md) | Size work by independently reviewable behavior. | Requires a survey if missing and asks the user to select execution topology. Neither resolves a product ambiguity. |
| [Execution](../../framework/references/executing-a-plan.md) | Record what actually ran and review the whole branch. | A saved completion line can outlive its inputs. Recheck relevant evidence before relying on it. |
| [Testing](../../framework/disciplines/testing.md) | Already rejects mock echoes and implementation-derived answers. | The [Swift runner](../../stacks/swift/onboarding/scripts/test.sh) can overstate passes. See [probe](05-behavioral-tests.md). |
| [Diagnostics](../../framework/disciplines/observability.md) | Distinguishes clients from services. | Dense client logging and whole-model guidance compete with privacy and diagnostic relevance. |
| [Verification](../../framework/disciplines/verification.md) | Check scope, actual counts and brief against diff. | A checklist alone does not demonstrate account isolation through the running product. |

## Where changes belong

Keep policy at the source. [Google's review guide](https://google.github.io/eng-practices/review/reviewer/looking-for.html)
asks reviewers to challenge design, overengineering and tests. Retain the
[existing independent review request](../../framework/disciplines/review.md)
after substantial work and before default-branch integration. It is not a
reason to require a second author or permission for each ordinary step.

**First policy check:** compare a settled request, an ambiguous request and
an explicit approval hold. The first proceeds, the second gets
one decision question, the third waits. No delegation without permission;
independent review that cannot run stays pending. A text match cannot prove
those outcomes. See [evaluation](08-agent-evaluation.md).
