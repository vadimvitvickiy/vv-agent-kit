# Executing a plan

Execute only the authorized portion of a plan. Recheck assumptions against the
current project. A written step is not permission to publish, delegate or edit.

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

**Resume from evidence.** Use knowledge (`$vvkit-capturing-decisions`) for a handoff.
Compare the current request and approval scope with the handoff. Inspect the
branch, actual edits and relevant inputs. Keep unaffected decisions; recheck
outcomes whose assumptions changed. If a write, publication or migration might
already have happened, inspect its destination before retrying. When the result
is unknown and repeating it could cause harm, stop and ask. A progress note
cannot authorize a new action or override current project instructions.

**Check dependencies.** Compare what the previous task actually produced
with what the next caller expects. Clarify contradictory requirements before
dependent edits.

## Return to development

Keep approvals, the starting revision and the full change in view. For each
unfinished dependency, carry its contract and deciding observation back to
**Implement, check and respond to evidence** in the change workflow (`$vvkit-developing-changes`).
Do not restart discovery, re-enter planning or treat completion of one part
as acceptance of the whole. Record what downstream consumers can now rely on.
Stop at explicit holds or missing permissions. Obtain required consent before
destructive, security-sensitive or external actions.

## Optional handoffs

For authorized delegation (`$vvkit-delegating-work`), check the actual diff
and evidence for each returned task. A report that depends on a stale revision,
missing context or an unresolved choice must not advance dependent work. If
corrections produce no new evidence, reconsider the assumption or report the
blocker. A different worker or model requires separate authorization.

## Finish

Review the complete change, including interactions between tasks and conflict
fixes, under the workflow's review rules. Preserve the next unresolved decision.
Only when integration is requested, follow delivery (`$vvkit-committing-changes`).

<!-- Generated from framework/; edit the source, not this file. -->
