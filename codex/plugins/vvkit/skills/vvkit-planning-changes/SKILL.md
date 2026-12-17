---
name: vvkit-planning-changes
description: "Use when an agreed design needs turning into an implementation plan, when a written plan is about to be carried out, or when resuming a plan part-way through after a break or a compaction."
---

# Planning changes

In Solo mode keep a single working context. Apply the relevant skills as
needed and choose the investigation order yourself. Keep design, plan and
verification evidence concise. Skip schedules and worker handoffs.

**A plan is the design turned into steps someone with no context can execute.** A fresh subagent, a
later session, or you after a compaction sees the plan and nothing else; whatever it leaves implicit
gets reinvented, differently.

Use the user's agreed outcome and constraints. Resolve material ambiguity with
`$vvkit-designing-changes`. A clear, authorized task can proceed directly.

## Coding rules

Use `$vvkit-applying-architecture-principles` when choosing an abstraction
or resolving a conflict between reuse and independent change.

Apply decomposition, modularisation, SOLID, DRY and YAGNI during implementation.
Split independent responsibilities into cohesive units. Keep each policy
with one owner and expose only what callers need. Preserve existing contracts
when extending behavior. Depend on narrow interfaces where implementations
vary. Share duplicated business rules while keeping coincidentally similar
code separate. Introduce abstractions only for a requirement that exists.

Plan how to reconstruct a failure across the changed boundaries. Include
correlated logs and traces, safe identifying fields and a failure-path check.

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

For managed tasks, choose the evidence the project can produce. Use
`task-start` with `--criteria FILE` for ordinary acceptance text. When the
project tracks versioned rules and its trusted runner reports exact passing
test IDs, use `--rules FILE`. Preserve the project's rule IDs, test names
and known implementation paths. Keep manual plans lightweight.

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
