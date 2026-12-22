# Engineering a change

**Follow the intended outcome, not a list of activities.** Keep four facts in
view: what must change, what must stay true, how to tell and what was observed.
A sentence is enough for a local correction. For longer work use the project's
existing plan. Do not invent a parallel record.

**Scope:** Answer the requested question. A reference does not authorize edits,
delegation, external actions or integration. Return evidence and limits to the caller.

## Rules that travel with the work

- **Respect project authority.** Start with the target project's `AGENTS.md`
  where present. Read applicable local rules, linked procedures and documents for
  the task, and the affected feature's requirements. Follow approved constraints even
  when another design seems preferable. A convention or existing violation
  is not permission to override a rule. If requirements conflict, identify
  the conflict and obtain an authorized decision before dependent work.
- **Maintain the project contract.** With every authorized change, check and
  [update affected rules and documents](disciplines/project-guidance.md#maintain-the-contract-with-the-change)
  before review. Keep accurate records intact. Report missing authority or
  required updates instead of silently leaving drift. Never turn a deviation
  into policy. Read-only work reports gaps without editing.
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

After context loss, restore current project rules and confirm the requested
scope. Recovery alone authorizes no continuation. Before resuming interrupted
work, [reconcile the handoff](disciplines/knowledge.md#keep-progress-separate-from-intent)
with current evidence; a summary cannot grant permission.

## Choose the deliverable

For every request, follow-up or resumed task, use the matching route before acting.
Routes combine. Before designing, writing or assessing tests, also read
[testing](disciplines/testing.md). For platform decisions follow the matching
[stack guidance](../stacks/README.md) before choosing an approach. Reuse
current guidance. Skip unrelated material; a simple answer should stay simple.

| Requested result | First question and stopping point |
|---|---|
| `vvkit init` or full onboarding | Start [project initialization](workflows/adopt.md#vvkit-init) here, not a shell command. Assess the documented engineering contract first; propose missing decisions and documentation before optional tools or edits. |
| `vvkit reconcile` or guidance cleanup | Follow [guidance repair](workflows/adopt.md#vvkit-reconcile) here. Inspect first; no unapproved edits. |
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
