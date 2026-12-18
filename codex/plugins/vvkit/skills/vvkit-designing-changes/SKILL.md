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

## Extend or refactor?

For a boundary change, follow a caller through the decision to its effect.
Compare direct extension with the smallest decomposition. Apply SOLID as
questions about this code, not reasons to add types:

- Which decisions change for different reasons? Separate those responsibilities
  and keep each shared rule in one place. Similar syntax alone is not a rule.
- Can the owner accept the variation without unrelated callers branching on
  it? Would every substitute still honor ordering, failures and lifecycle?
- Does each consumer depend only on capabilities it uses? Keep domain policy
  independent of storage and transport. Use dependencies (`$vvkit-injecting-dependencies`)
  where construction hides that boundary.

If the existing boundary fits, extend it. Otherwise name the constraint,
protect the old contract with passing behavioral checks, change the structure
and rerun those same checks **before** enabling the new behavior. Resolve
regressions separately. Do not preserve a known defect as a requirement.

For example, adding a second account may require isolating cache ownership.
Check both restoration and a late response from the previous account; fixing
one need not fix the other. Filtering rows already on screen needs neither
a new storage layer nor a new fetch. Prefer the smaller change in both cases.

## Derive boundaries from the project

For a change spanning components, read the applicable project decisions and
trace a comparable feature from its caller to its effects. Identify which
constraints are required, which are local conventions and which are just one
implementation. Scope a convention to the subsystem where it holds. If two
patterns coexist, compare their contracts and reasons for changing; neither
recency nor frequency decides which fits.

When several sources contribute to one outcome, identify who reconciles them,
which source is authoritative when they disagree, and who interprets the result.
Would changing how data arrives force unrelated consumers to change their
rules? Would a new presentation requirement alter data acquisition? If so,
move the leaking decision behind the smallest meaningful contract. Prefer an
existing owner that already makes that decision. If no precedent fits, explain
the boundary in terms of the current requirement, not a preferred pattern.
Do not introduce a layer that only forwards calls to complete a diagram.

## When there is no reliable precedent

A small codebase may show how to render a result but say nothing about who
should produce it. For the first cross-boundary change, establish the missing
contracts **before implementation**. Use the existing design note or a short
inline decision, not a mandatory template or approval round.

1. Trace one normal operation and one partial failure. For each independently
   changing fact name its identity, lifetime, authoritative source, permitted
   writer and what happens on failure or a late result. Do not lose information
   another decision needs or replace unrelated state as one snapshot.
2. Assign owners for external translation, persistence, coordination, business
   rules and presentation where applicable. Keep source-specific details out
   of consumers. Do not make a UI component coordinate unrelated sources or
   a storage implementation interpret remote responses merely because it
   holds the result. Combine responsibilities only when they change together;
   explain why. These are decisions, not required classes.
3. Challenge the proposed boundaries with one realistic variation. For a
   replaceable dependency, describe how a second implementation could satisfy
   the consumer contract, including failures and timing. If substitution
   requires rewriting the consumer or duplicating policy, revise the boundary
   now. Do not implement hypothetical alternatives.

Before removing or narrowing an existing seam, check its callers, requirements,
checks and relevant history. One implementation is not proof the contract is
unused. Preserve required substitution and explain where it moves. If intent
is missing, prefer a compatible change; ask only when the choice affects the
product or authority and cannot be resolved from evidence.

## Shape the design

- **Data shape first.** Get the types and their states right before the logic; make illegal states
  unrepresentable rather than checked for.
- **Preserve distinctions callers act on.** Before collapsing outcomes into a
  missing value, count or flag, ask whether two causes require different actions.
  An empty result can mean “nothing matched” or “source unavailable”. If one
  clears the screen and the other preserves cached data, carry that distinction
  to the decision owner. If both lead to the same action, keep the simpler type.
  Map technical errors to stable meanings; keep raw diagnostics out of the contract.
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
