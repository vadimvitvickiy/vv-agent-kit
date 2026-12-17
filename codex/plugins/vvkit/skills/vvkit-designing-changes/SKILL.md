---
name: vvkit-designing-changes
description: "Use when asked to build, add or change behavior and the approach has not been agreed yet, when a request is open-ended or ambiguous about scope, or when an idea needs shaping into a design before any code is written."
---

# Designing changes

In Solo mode inspect callers and alternatives inline. Record the architecture
decision, regression case and diagnostic coverage before design. Keep the
design proportional to the risk and revisit it when evidence changes.

**Agree on what to build before building it.** The expensive failure is a correct implementation of
the wrong thing, found when the human reads a finished diff.

## Match the design to the decision

- A feasibility question needs evidence and a conclusion. Label experiments as disposable.
- For a bounded change, identify the intended behavior and a check that distinguishes
  it from the current behavior. Proceed when the request already settles the design.
- For architectural work, record ownership, interfaces, failure modes and acceptance
  criteria. Preserve any explicit design or approval stages the user requested.
- Inspect relevant files and history first. Use `$vvkit-architecture-surveyor` when
  sibling implementations or ownership are unclear. Apply it inline or follow
  `$vvkit-delegating-work` for authorized delegation.
- Ask only about consequential unresolved choices. Reuse decisions already made.
  When the scope expands, explain what changed before making a new commitment.

## Decide whether to refactor first

Use `$vvkit-applying-architecture-principles` to compare boundaries and decide
which behavior needs protection before implementation.

Use decomposition, modularisation, SOLID, DRY and YAGNI when assessing
the feature. Trace existing callers and ownership. Compare extending the
current code with the smallest extraction that preserves its contracts.
If the feature would duplicate a policy, mix independent responsibilities
or invert a dependency in the wrong direction, identify a concrete caller
at risk. Protect its behavior with a regression test and verify the refactor
separately before implementation. Defer unrelated cleanup.

## Define the observable outcome

Identify the input, trigger and result that would distinguish the change
from the current behavior. For a refactor, name the behavior to preserve.
When an existing requirement is versioned, retain its identifier and record
a new version if the expected behavior changes. Reuse an existing spec or
ticket where possible. A small fix can keep its acceptance case inline.

For consequential changes, include a case capable of exposing a plausible
mistake. For example, after a lost acknowledgement, count committed records
by operation ID. A successful retry alone cannot detect duplication.

## Check the design where it can fail

Test assumptions that could change the decision. For changing data contracts,
check compatibility and validation at the boundary. For shared state, identify
write ownership. For interrupted operations, specify how to tell whether a
prior attempt took effect before retrying. Prefer the existing design when
it meets the requirement without unrelated changes.

## Present the decision

- Compare alternatives when the trade-off matters. State the recommended choice,
  evidence, assumptions and any downside the user needs to weigh.
- Keep implementation details open when the outcome and boundaries suffice.
  For structured handoffs, include concrete examples and intermediate checks.
- Store durable designs with the project's existing designs. Keep temporary plans
  in the project's ignored workspace. Review the design for contradictions.
- Use `$vvkit-planning-changes` for work that needs coordination or a resumable plan.
  Follow user, host and repository requirements for approvals throughout.
