# Framework completion plan

Scope: improve the existing kit, not a second runtime or a sample product.
All eight baseline questions were addressed in source. See the [roadmap](roadmap.md) for subsequent release review and remaining evidence.
Each row links to the research, decision and review record. The [workflow](engineering-workflow.md) defines
responsibilities; the [research synthesis](research/09-synthesis.md) records the
first implementation pass. This list is for maintainers, not project policy.

| Order | Question to resolve | Exit criterion |
|---|---|---|
| [1. Architecture](framework/01-architecture.md) | Who owns the next decision and the end of the task? | Specialists return evidence, not a new workflow. Self-review covers the actual change. |
| [2. Context](framework/02-context.md) | What does the current decision require? | Find relevant sources, retain the deciding facts, reopen stale evidence and stop. No unconditional file sweeps. |
| [3. Onboarding](framework/03-onboarding.md) | What must an existing product adopt? | Minimal setup preserves existing instructions and links; new tooling and layout require a separate choice. |
| [4. Continuity](framework/04-continuity.md) | What survives interruption? | Separate intent from temporary progress. A new session reconciles changed inputs and uncertain effects before continuing. |
| [5. Adaptability](framework/05-adaptability.md) | How much structure is useful? | Scale guidance to uncertainty and dependencies, not provider labels. Preserve approvals and engineering standards. |
| [6. Guide architecture](framework/06-skills.md) | Where does each rule live? | Remove competing instructions and make specialist entry and return paths explicit. |
| [7. Portability](framework/07-hosts.md) | Which operations are actually available? | One source for policy; respect capability, permissions and independence. |
| [8. Review](framework/08-review.md) | Is the complete path coherent? | Inspect entry, handoffs, role boundaries and document links. Report remaining release gates independently of source completion. |

Use the evidence in [the kit audit](research/01-kit-audit.md), [product comprehension](research/02-product-comprehension.md),
[living requirements](research/03-living-requirements.md) and [agent evaluation](research/08-agent-evaluation.md).
Check the relevant source and linked references at each increment. No product trials
in this pass. Ask the user about a separate UI/API product only after kit readiness.

See the [independent architecture review](framework/independent-review.md) for the original findings on `983e00c` and focused re-review closing all twelve.
