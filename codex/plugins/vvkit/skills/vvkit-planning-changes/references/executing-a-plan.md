# Executing a plan

Execute only the authorized portion of a plan. Recheck assumptions against the
current project. A written step is not permission to publish, delegate or edit.

## Contents

- [Before the first task](#before-the-first-task)
- [The task loop](#the-task-loop)
- [Rulings, not stalls](#rulings-not-stalls)
- [A subagent per task](#a-subagent-per-task)
- [The final review](#the-final-review)
- [Finish](#finish)

## Before the first task

**Respect the chosen workspace.** If isolation is needed, check first whether you are already in one: `git rev-parse --git-dir`
differs from `git rev-parse --git-common-dir` inside a linked worktree — and inside a submodule,
which `git rev-parse --show-superproject-working-tree` tells apart. If a new worktree is needed, ask
before creating one, and use the harness's own worktree tool when there is one: a
`git worktree add` behind the harness's back creates state it cannot see or clean up. A project-local
worktree directory must be gitignored before the first worktree goes in it, or the whole tree gets
committed. Never start on the default branch without the human's consent.

**Establish a baseline.** Check the behavior at risk and run mandatory project
checks. Distinguish existing failures from new regressions. If a failure blocks
reliable verification, report the gap rather than claiming success.

**Resume from evidence.** For work spanning sessions, keep progress in the
project's existing plan or a private note beside it. Record the last checked
revision, outcome, open questions and next action. Reconcile this with the
working tree and history before continuing. If inputs changed, recheck affected
results. Inspect uncertain writes before repeating them.

**Scan for conflicts between tasks.** For each task that consumes what an earlier one produces,
compare the two Interfaces blocks and record what you found. Resolve technical mismatches against the intended
behavior. Clarify contradictory requirements before dependent tasks.

## The task loop

1. **Read the task's own text**, every time — including tasks you remember. What you remember is a
   summary; the task has the exact values, signatures and test cases.
2. **Implement the next behavior.** Follow `$vvkit-writing-tests` for changes
   and regressions. Preserve existing checks during refactoring. Address planned
   diagnostic gaps with `$vvkit-writing-logs` while the code is in view.
3. **Compare actual and expected results.** For a mismatch, use
   `$vvkit-debugging-systematically`. If the boundary is wrong, revisit
   `$vvkit-designing-changes`. Do not change the expectation to fit the result.
4. **Check the outcome.** Use `$vvkit-verifying-changes`. Report missing checks
   explicitly. Record relevant findings for dependent tasks and note the original
   revision so review covers the entire change, including uncommitted edits.

Redirect long test output to a file and read its tail. Everything a command prints stays in context
for the rest of the session and is re-read on every later turn.

## Rulings, not stalls

Resolve ordinary technical choices inline. If a decision changes product behavior
and existing requirements do not settle it, ask about the specific difference.
Stop at explicit holds, missing permissions or unsafe uncertainty. Obtain required
consent before destructive, security-sensitive or external actions. Continue
within authorized scope without asking for confirmation between routine tasks.

## A subagent per task

If authorized to use a fresh implementer for each task, coordinate rather than
implementing fixes outside the review path. `$vvkit-delegating-work` covers the spawn prompt; on top of it:

- **Hand over files, not pastes.** Write each task's text and each review's diff to a file and pass
  the path. Anything pasted into a spawn prompt, or printed back, stays in the coordinator's context.
- **Batch small same-shape tasks** — the same one-line change across several files — into one spawn,
  reviewed as one diff.
- **Choose each model by role, and set it explicitly** — `$vvkit-choosing-subagent-models`.
- **Require a status from the implementer**: done, done with concerns, needs context, or blocked.
  Read concerns before review. Give missing context and re-spawn. A blocked implementer needs
  something to change — more context, a more capable model, a smaller task, or a ruling on the
  plan — never the same spawn again.
- **Review every task**, against both the design and the code's quality, from the task's diff file
  and the constraints block copied verbatim. Never tell a reviewer what not to flag; a finding you
  expect to be wrong is adjudicated after it is raised, not suppressed before.
- **Bound corrections.** Recheck the relevant finding after a fix. If retries
  yield no new evidence, investigate the assumption or report the blocker.
  A different worker or model requires separate authorization.

## The final review

Review the whole change against the design, including failure paths the tests
miss. Use `$vvkit-reviewing-code` for independent review after substantial work
and before merging to the default branch. If unavailable, identify any separate
pass as self-review and leave independent review pending. Recheck after fixes.

## Finish

Report the behavior demonstrated, remaining gaps and consequential decisions.
Keep unresolved work recoverable. Only when integration is requested, follow
`$vvkit-committing-changes` within the permissions granted.
