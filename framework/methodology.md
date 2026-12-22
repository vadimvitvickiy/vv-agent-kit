# Engineering a change

**Follow the intended outcome, not a list of activities.** Keep four facts in
view: what must change, what must stay true, how to tell and what was observed.
A sentence is enough for a local correction. For longer work use the project's
existing plan. Do not invent a parallel record.

## Rules that travel with the work

- **Personal use only.** Keep vvkit setup, activation and private notes out of the product.
  Follow team rules; private notes are not policy. For relevant history or
  durable decisions, [check knowledge permissions](disciplines/knowledge.md#personal-notes)
  and maintain useful findings only within approved scope.
- **Respect scope.** References grant no permission to edit, delegate, integrate
  or act externally. A design is not implementation authority. Review is read-only.
- **Follow project authority.** Start with the target project's `AGENTS.md`
  where present, applicable local instructions, linked procedures and feature
  requirements. Neither convention nor existing violations override approved
  constraints. Resolve technical facts yourself. Ask when a conflict or open
  choice changes product behavior, authority or safety, before dependent work.
- **Maintain the contract.** Within scope, [maintain project-required guidance](disciplines/project-guidance.md#maintain-the-contract-with-the-change)
  before review. Keep accurate records intact. Report missing authority or
  required updates. Never turn a deviation into policy.
- **Preserve meaning.** Carry scope, revision, authority and acceptance criteria
  through handoffs. Return evidence and limits to the caller, not a second
  workflow. Missing evidence is not a pass.
- **Pay for the next decision only.** Follow relevant links. Reopen decisions
  challenged by new evidence. Preserve unrelated work. Never repeat an external
  action whose outcome is unknown.

After context loss, restore project rules and confirm scope. Recovery alone
never authorizes continuation. [Reconcile interrupted work](disciplines/knowledge.md#keep-progress-separate-from-intent)
against current evidence, not presumed consent from a summary.

## Choose the deliverable

For every request, follow-up or resumed task, use the matching route before acting.
Routes combine. Before designing, writing or assessing tests, also read
[testing](disciplines/testing.md). For platform decisions follow the matching
[stack guidance](../stacks/README.md) before choosing an approach. Reuse
current guidance. Skip unrelated material; a simple answer should stay simple.

| Requested result | First question and stopping point |
|---|---|
| `vvkit init` or onboarding | Give a read-only [personal orientation](workflows/adopt.md#vvkit-init), not repository setup. |
| `vvkit reconcile` or guidance cleanup | Compare [personal knowledge](workflows/adopt.md#vvkit-reconcile) with current evidence; report team gaps. |
| Assess project practices | Follow [project adoption](workflows/adopt.md). A report alone never permits edits. |
| Implement or resume | Follow the [change workflow](workflows/change.md) at the first unanswered decision. Stop at verified work or a specific gap. |
| Explain a product | [Explore](disciplines/exploration.md) one path from entry to effect. Return the explanation and its limits. |
| Diagnose only | [Investigate](disciplines/diagnosis.md) the first divergence. Return the supported cause or missing observation, not a patch. |
| Recommend a design | [Design](disciplines/design.md) around the affected contracts. Return the recommendation and trade-offs. |
| Plan only | [Plan](disciplines/planning.md) the order, dependencies and final evidence. Do not execute. |
| Review only | [Review](disciplines/review.md) the exact requested scope without editing. Return findings and coverage limits. |
| Assess an outcome | [Verify](disciplines/verification.md) against the requirement. Separate observations from assumptions. |

For a named role, follow its [assignment](disciplines/delegation.md#choose-one-bounded-question).
Return the result to the open decision or stop at the standalone deliverable.

## Project guidance and delivery

- When asked to establish or revise standing instructions, use [project guidance](disciplines/project-guidance.md).
  Keep current product rules and rationale in [feature knowledge](disciplines/knowledge.md).
- For commits, pull requests, merges or rebases, use [delivery](disciplines/delivery.md).
  [Check both sides](disciplines/conflicts.md) even when Git reports no conflicts.
  Review never authorizes delivery.
