---
name: vvkit-designing-changes
description: "Use when asked to build, add or change behavior and the approach has not been agreed yet, when a request is open-ended or ambiguous about scope, or when an idea needs shaping into a design before any code is written."
---

# Designing changes

**Scope:** Answer the requested question. A reference does not authorize edits,
delegation, external actions or integration. Return evidence and limits to the caller.

## Codex runtime

Load referenced skills by reading their SKILL.md. Surveyor, reviewer and runner
skills are role instructions, not registered agent types or enforced tool allowlists.
Delegate only when available and permitted. Inline analysis is not independent
review. Respect session, project and user limits; never override required approvals.
Claude hooks and plugin commands are not active in this package. Existing
`.claude/context/` paths refer to project documents, not Codex configuration.

**Resolve product choices before making them in code.** If the intended result
is clear and implementation was requested, make technical decisions within that
scope. Do not require approval of every intermediate step. Preserve explicit
user, project and host approval requirements.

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
  survey use a read-only architecture surveyor when delegation is allowed and useful;
  otherwise inspect the relevant code yourself.
- If two product outcomes remain plausible, show one case where they differ,
  recommend one and ask which is intended. Pause dependent work, not unrelated
  authorized tasks. Do not ask the user to choose implementation mechanics.
- Example: after a timeout, does pressing Send again retry the pending operation
  or create a new one? Ask only if the product has not already settled it.

## Say the premises out loud

- A premise is what was already true and nobody said. Nothing checks it, so rounds of careful design
  on a wrong one deliver the wrong thing more convincingly each time.
- Ask **what would have to be true for this to be the right approach?** — who needs it, what the
  problem costs today, what it is assumed to be free of. Write the answers in the note.
- Measure a premise that is cheap to measure. Compensation code for an unmeasured problem is the
  typical casualty.
- **Recheck assumptions as evidence changes.** Re-read them when fixes keep landing on new variants of one
  problem, or when work goes unusually smoothly.

## Decide where responsibilities belong

Trace the requested behavior through its consumers. Use project decisions and
comparable work to distinguish required contracts from incidental structure.
Where no precedent fits, derive the boundaries from the behavior and constraints.

Apply SOLID as questions about the proposed change:

- Which decisions change together? Keep them cohesive. Give each rule one
  owner and hide details that other components should not need to know.
- Can the owner accommodate this change without unrelated consumers changing
  or duplicating policy? Depend on the capabilities each consumer needs, not
  implementation details. Use dependencies (`$vvkit-injecting-dependencies`) when needed.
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
- Keep durable decisions with the project's designs. Distinguish requirements
  from assumptions. Resolve contradictions rather than guessing product intent.
- When implementation is authorized, carry the decision into the
  change workflow (`$vvkit-developing-changes`) at the next unresolved question. Use
  planning (`$vvkit-planning-changes`) when changes depend on one another. Do not restart
  discovery or ask again about settled decisions.

Optional when applicable and available: `$vvkit-architecture-surveyor`.

<!-- Generated from framework/; edit the source, not this file. -->
