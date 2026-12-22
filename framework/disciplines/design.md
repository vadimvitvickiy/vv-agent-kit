# Designing changes

**Resolve product choices before making them in code.** If the intended result
is clear and implementation was requested, make technical decisions within that
scope. Do not require approval of every intermediate step. Preserve explicit
user and project approval requirements.

## Match the design to the question

- Feasibility: answer with evidence. Label any authorized experiment disposable.
- Local change: identify the affected behavior and a distinguishing check inline.
- Architectural change: explain ownership, the contract at risk and the smallest
  extension or refactor that protects it. Record decisions for dependent work.
- Design only: present the recommendation and stop. Write files only if requested
  or authorized. Do not treat agreement with a design as a request to implement.

## Understand before asking

- **Read before you ask** — files, docs, recent commits. Do not spend the human's attention on what
  the code answers.
- Trace affected callers, type ownership and previous extensions. For a wider
  survey or an independent challenge to a boundary, consider a
  [bounded question](delegation.md#choose-one-bounded-question) only when
  delegation is permitted and useful. Otherwise inspect it yourself.
- If two product outcomes remain plausible, show one case where they differ,
  recommend one and ask which is intended. Pause dependent work, not unrelated
  authorized tasks. Do not ask the user to choose implementation mechanics.
- Example: after a timeout, does pressing Send again retry the pending operation
  or create a new one? Ask only if the product has not already settled it.

For a version-sensitive unknown use [technical research](../roles/researcher.md).
For a consequential ownership change use the [design challenge](../roles/design-challenger.md)
to test the proposal against a simpler alternative. Work inline unless a
separate handoff is authorized and worthwhile.

## Say the premises out loud

- For each material guarantee, trace its owner and other callers. Name a
  plausible way the proposed change could break it, even on a successful return.
- Ask **what must be true for this approach to work?** Verify technical facts
  directly. For unresolved assumptions, state which decision depends on each,
  what would go wrong and how to check it. Keep consequential assumptions
  with the affected decision, not among approved guarantees.
- **Recheck assumptions as evidence changes.** Re-read them when fixes keep landing on new variants of one
  problem, or when work goes unusually smoothly.

## Decide where responsibilities belong

Trace the requested behavior through its consumers. Use project decisions and
comparable work to distinguish required contracts from incidental structure.
For an affected boundary, compare the proposed ownership and calls with the
approved direction for **new** work. Respect the scope of legacy exceptions.
Where no precedent fits, derive a local design from behavior and constraints.
If the choice would set contested project policy or require an exception,
show the alternatives and obtain a decision before dependent work. Do not
turn a local solution into a project rule or rerun onboarding for a routine fix.

Apply SOLID as questions about the proposed change:

- Which decisions change together? Keep them cohesive. Give each rule one
  owner and hide details that other components should not need to know.
- Can the owner accommodate this change without unrelated consumers changing
  or duplicating policy? Depend on the capabilities each consumer needs, not
  implementation details. Use [dependencies](dependencies.md) when needed.
- What guarantees do callers rely on? Check that alternatives preserve them.
  Before changing a boundary, establish its purpose and account for each
  guarantee that the request does not explicitly change.

Extend directly when the existing design fits. Otherwise identify the specific
obstruction, protect required behavior, refactor only what blocks the change
and verify preservation before adding new behavior. Do not preserve a known
defect as a requirement or introduce abstractions for hypothetical needs.

## Shape the design

- **Data shape first.** Get the types and their states right before the logic; make illegal states
  unrepresentable rather than checked for.
- **Preserve distinctions callers act on.** Combine outcomes only when doing
  so leaves the consumer able to make every required decision.
- **Parse at the boundary, trust inside.** Validate outside data once, where it enters; keep business
  logic in pure functions behind that boundary.
- **Subtract before you add.** Look for complexity the change lets you remove first.
- **Operations that can be retried or interrupted are idempotent** — run twice, or after a crash
  halfway, they end in the same state.
- **Shared mutable state gets one writer**, enforced by the structure. If two parts do not need the
  same mutable thing, give each its own.
- **Extend, never disguise data.** A function that takes another type is asking for a sibling that
  takes yours. Hand-building another layer's type from data that never came from there invents fields
  everything downstream trusts.
- In an existing codebase, follow its patterns. Improve what the change touches when it gets in the
  way; propose nothing that does not serve the goal.

## Hand the decision forward

- Compare alternatives where there is a real trade-off. Name the affected caller,
  what stays true, how failure would appear and how to verify the result.
- When materially different failures look alike, [identify the first distinguishing observation](observability.md).
  Name an existing signal, the smallest missing observation or an access gap.
  A design request alone does not authorize instrumentation or fault injection.
- Keep durable decisions with the project's designs. Distinguish requirements
  from assumptions. Resolve contradictions rather than guessing product intent.
- When implementation is authorized, carry the decision into the
  [change workflow](../workflows/change.md) at the next unresolved question. Use
  [planning](planning.md) when changes depend on one another. Do not restart
  discovery or ask again about settled decisions.
