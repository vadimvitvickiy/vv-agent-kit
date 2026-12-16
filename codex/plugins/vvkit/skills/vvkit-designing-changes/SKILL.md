---
name: vvkit-designing-changes
description: "Use when asked to build, add or change behavior and the approach has not been agreed yet, when a request is open-ended or ambiguous about scope, or when an idea needs shaping into a design before any code is written."
---

# Designing changes

**Agree on what to build before building it.** The expensive failure is a correct implementation of
the wrong thing, found when the human reads a finished diff.

## Codex runtime

Load referenced skills by reading their SKILL.md. Surveyor, reviewer and runner
skills are role instructions, not registered agent types or enforced tool allowlists.
Use a generic subagent only when delegation is available and permitted; otherwise
perform the role inline. Follow the active session's model, context and permission
rules. User authorization takes precedence over imported workflow approval gates.
Claude hooks and plugin commands are not active in this package. Existing
`.claude/context/` paths refer to project documents, not Codex configuration.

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

## Say the premises out loud

- A premise is what was already true and nobody said. Nothing checks it, so rounds of careful design
  on a wrong one deliver the wrong thing more convincingly each time.
- Ask **what would have to be true for this to be the right approach?** — who needs it, what the
  problem costs today, what it is assumed to be free of. Write the answers in the note.
- Measure a premise that is cheap to measure. Compensation code for an unmeasured problem is the
  typical casualty.
- **Premises stay live after approval.** Re-read them when fixes keep landing on new variants of one
  problem, or when work goes unusually smoothly.

## Shape the design

- **Data shape first.** Get the types and their states right before the logic; make illegal states
  unrepresentable rather than checked for.
- **Parse at the boundary, trust inside.** Validate outside data once, where it enters; keep business
  logic in pure functions behind that boundary.
- **Redesign, do not bolt on.** Ask what you would have built had the requirement been there from the
  start; deliver that in pieces. A requirement bolted onto the old shape leaves both shapes behind.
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

## Present the decision

- Compare alternatives when the trade-off matters. State the recommended choice,
  evidence, assumptions and any downside the user needs to weigh.
- Keep implementation details open when the outcome and boundaries suffice.
  For structured handoffs, include concrete examples and intermediate checks.
- Store durable designs with the project's existing designs. Keep temporary plans
  in the project's ignored workspace. Review the design for contradictions.
- Use `$vvkit-planning-changes` for work that needs coordination or a resumable plan.
  Follow user, host and repository requirements for approvals throughout.
