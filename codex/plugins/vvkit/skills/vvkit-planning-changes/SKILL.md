---
name: vvkit-planning-changes
description: "Use when an agreed design needs turning into an implementation plan, when a written plan is about to be carried out, or when resuming a plan part-way through after a break or a compaction."
---

# Planning changes

**A plan is the design turned into steps someone with no context can execute.** A fresh subagent, a
later session, or you after a compaction sees the plan and nothing else; whatever it leaves implicit
gets reinvented, differently.

## Codex runtime

Load referenced skills by reading their SKILL.md. Surveyor, reviewer and runner
skills are role instructions, not registered agent types or enforced tool allowlists.
Use a generic subagent only when delegation is available and permitted; otherwise
perform the role inline. Follow the active session's model, context and permission
rules. User authorization takes precedence over imported workflow approval gates.
Claude hooks and plugin commands are not active in this package. Existing
`.claude/context/` paths refer to project documents, not Codex configuration.

Use the user's agreed outcome and constraints. Resolve material ambiguity with
`$vvkit-designing-changes`. A clear, authorized task can proceed directly.

## Identify dependencies

Name the affected components and who owns shared interfaces. For uncertain
ownership, use `$vvkit-architecture-surveyor` inline or through authorized
delegation. List exact files when another task or a fresh worker needs them.

## Size tasks by what a reviewer could reject

- A task is the smallest unit with its own test cycle that a reviewer could reject while approving its
  neighbor. Fold setup and scaffolding into the task that needs them.
- Give each task its scope, dependencies, expected behavior, failure cases and
  acceptance checks. Include exact paths and interfaces when other tasks rely on them.
- Leave the implementation method open for independent work. When structured
  guidance is selected, give ordered steps, commands, expected observations
  and a stop condition for unexpected results.

## Carry the constraints

Keep the original goals, non-negotiable constraints and their sources available
to the executor. Link each material requirement to its owning task and a
specific check. Include the version when one exists. Distinguish tests already
linked to a rule from checks that still need to run.

Where an unresolved decision blocks work, name it and continue independent
tasks. Replace vague steps with the relevant failure case and expected result.
Keep sensitive or held-out test inputs outside worker briefs.

## Review it against the design

- Every requirement points to a task that implements it.
- Every name and signature is spelled the same where produced and consumed — `clearLayers()` in Task 3
  and `clearAllLayers()` in Task 7 is a bug found here for free.
- Honor the requested execution mode. Default to inline work. Route authorized
  delegation through `$vvkit-delegating-work` and keep a single writer per workspace.

## Carrying it out

The workspace, the progress ledger that survives compaction, the per-task loop, rulings and the final
review: `references/executing-a-plan.md`. Read it before the first task.

## Before handing the plan over

- [ ] The intended outcome and applicable approvals are clear
- [ ] Every task has boundaries and independently checkable acceptance criteria
- [ ] The executor can recover the authoritative constraints
- [ ] The review focus lists what no test covers yet, or says nothing is missing
- [ ] No placeholder survives, and every name matches across tasks
