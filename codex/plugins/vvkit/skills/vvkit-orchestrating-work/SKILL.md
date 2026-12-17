---
name: vvkit-orchestrating-work
description: "Use when selecting or resuming an execution mode, assigning responsibilities, or deciding whether to delegate work."
---

# Orchestrating work

## Choose the execution mode first

Honor the user's selection or the task's recorded execution policy. If the
two conflict, resolve the conflict before dispatch. Guidance intensity is a
separate choice. A complex problem can stay on one model with minimal guidance.

- **Solo** keeps every role on the active model. Do research, implementation,
  troubleshooting, self-review and verification inline. Skip worker selection,
  subagents, model switches, schedules and handoff reports. Run authorized
  deterministic tools directly. Resume from evidence without repeating work.
- **Collaborative** keeps the main task with the host. Delegate selected
  assignments only when authorized.
- **Orchestrated** uses a dependency schedule. Claim ready assignments and
  reconcile outstanding attempts before assigning more work.

Preserve acceptance criteria, project constraints and required approvals in
all modes. If independent review is mandatory, report that requirement as
pending in Solo. Never present an author's second pass as independent review.

Without a requested mode or existing assignment, start inline. For managed
work, check the recorded next action and current evidence before proceeding.
An interrupted test or assignment needs reconciliation before another attempt.

## Decide whether to delegate

- Keep small, clear tasks inline. Test and review rules still apply.
- Where permitted, delegate when an independent check or isolating verbose output justifies
  briefing and verifying another worker.
- **Repetitive mechanical work across many sites:** do one unit by hand, then build the script or
  tool that matches it for the rest. Check the tool's output against the hand-done unit.

## Assign responsibilities

Read only the relevant entries in references/roles.json. Resolve skill names
through the installed kit or the portable guide command. A role defines the
work and expected evidence. It grants no permissions and selects no model.
For custom roles, specify the same boundary and expected output in the task.

Use one writer per workspace. For an authorized handoff, follow
`$vvkit-delegating-work` and use `$vvkit-choosing-subagent-models` for the
worker route. Check results against the original criteria. Return concrete
discrepancies, bound retries and preserve access and destination limits.
