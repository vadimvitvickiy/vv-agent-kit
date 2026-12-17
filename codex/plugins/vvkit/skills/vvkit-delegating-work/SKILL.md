---
name: vvkit-delegating-work
description: "Use when a change is expected to span multiple files or modules, or when deciding whether to hand work to subagents, run them in parallel, or keep it in the main conversation."
---

# Delegating work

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

**One writer per workspace.** Outside Solo, use authorized independent readers when they improve coverage.
Keep decisions with the coordinator.

## Route by capability

- Start inline. Delegate only within the user's authorization and host permissions.
  For native agents apply `$vvkit-choosing-subagent-models`, including its inheritance rules.
- For a managed task use its approved profile and supported role. Confirm the
  destination, access and brief before dispatch. A profile cannot grant permissions.
  If the required route is unavailable, report the blocker. Never switch providers
  or disclose repository context implicitly.
- Match guidance to the role and task. Native keeps the required task contract.
  Minimal adds the key constraint. Guided names likely omissions. Structured gives
  ordered steps, examples and intermediate checks for workers needing stronger support.
  Keep acceptance criteria and authority identical. On a missed check, supply the
  specific gap before considering a different route.
- For local Git reviews, keep the review within the authorized environment.
  Use `$vvkit-reviewing-code` with the assigned local run ID. Model adapters
  accept only synthetic review fixtures.
- For synthetic reviews with the optional runtime, read
  [worker routing](references/worker-routing.md). Keep manual operation available.

## Gate

- Keep small, clear tasks inline. Test and review rules still apply.
- Delegate when an independent check or isolating verbose output justifies
  briefing and verifying another worker.
- **Repetitive mechanical work across many sites:** do one unit by hand, then build the script or
  tool that matches it for the rest. Check the tool's output against the hand-done unit.

## Ownership and context

Keep scope and unresolved decisions with the coordinator. For an independent
inspection, use a fresh reader when the approved brief contains enough context.
Keep work together when earlier decisions must stay consistent across files.

Use one writer per working tree. For authorized parallel changes, isolate each
writer in a separate workspace and integrate the results one at a time. Verify
the combined result. Use independent review for consequential changes when
permitted and label self-review accurately.

## The spawn prompt

Give the worker the objective, access boundaries and evidence needed to
check the outcome. Include relevant paths and ruled-out approaches when known.
Keep context within the approved data boundary. Specify a response schema when
a consumer requires one. For open-ended work, let the worker choose its approach.

## Accepting a result

Check decision-critical citations against the actual source. Verify counts,
exit status and executed cases using the relevant tools. For high-risk
decisions seek an independent check where authorized, or test a plausible
counterexample yourself. Preserve uncertainty when evidence is missing or
reviewers disagree.

## Common mistakes

| Mistake | Why it fails |
|-|-|
| Fanning out implementers to go faster | Without isolated workspaces writers can overwrite changes |
| Delegating the plan | The coordinator owns scope and unresolved decisions |
| Accepting a subagent's "done" | It reports what it intended |
| Delegating a trivial edit | A handoff can cost more than the work |
| Omitting acceptance criteria | The coordinator cannot verify the result |
| Implicit nested delegation | Each additional worker needs host support and authorization |
| Re-reading a result that timed out | Reconcile the original attempt before retrying |
| Reporting a background agent's result before it lands | You do not know what it found until the notification arrives |

For native agent configuration, consult the
[host reference](references/subagent-reference.md) if it matches the active host.
