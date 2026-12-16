---
name: vvkit-delegating-work
description: "Use when a change is expected to span multiple files or modules, or when deciding whether to hand work to subagents, run them in parallel, or keep it in the main conversation."
---

# Delegating work

**One writer per workspace.** Use independent readers when they improve coverage.
Keep decisions with the coordinator.

## Codex runtime

Load referenced skills by reading their SKILL.md. Surveyor, reviewer and runner
skills are role instructions, not registered agent types or enforced tool allowlists.
Use a generic subagent only when delegation is available and permitted; otherwise
perform the role inline. Follow the active session's model, context and permission
rules. User authorization takes precedence over imported workflow approval gates.
Claude hooks and plugin commands are not active in this package. Existing
`.claude/context/` paths refer to project documents, not Codex configuration.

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
