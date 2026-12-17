# Executing a plan

**Resume from evidence for this assignment.** Separate manual work from
managed runs. Never infer success from a worker's summary alone.

In Solo mode perform all steps inline. A plan step is a checkpoint for the
same model. Skip worker routing and preserve the original acceptance checks.

## Before the first task

- Record the starting revision and existing changes, including untracked files.
  Identify the workspace owner. Respect host rules for isolation and worktrees.
- Check dependencies and interfaces between tasks. Resolve conflicting requirements
  before changing dependent code.
- Establish a baseline for affected checks. Record pre-existing failures so a
  regression cannot disappear into them. Follow required repository gates.

## While coding

Apply the plan's decomposition, modularisation, SOLID, DRY and YAGNI rules.
If implementation exposes a missing boundary, isolate the smallest necessary
refactor and verify existing behavior before building on it. Exercise the
changed path and inspect its logs and traces before handing off.

## State and recovery

- **Manual plans.** Keep a progress ledger beside the plan, with a
  `.progress.md` suffix and the plan path first. Record each task's changes,
  evidence and unresolved decisions. After interruption, reconcile the ledger
  with the current files, commit range and test results before continuing.
  Ignore a ledger naming another plan.
- **Managed runs.** Treat the runtime as the sole owner of task status.
  For vvkit's optional synthetic review pilot, keep the root ID, database location
  and profile name. From the kit checkout use `python3 -m runtime.vvkit coordinate RUN`
  to follow a retry across hosts without dispatch. Check the active run ID,
  assignment digest, attempt and verdict before
  accepting completion. A human-readable summary may point to the run.
  Never use a ledger marker to override a stale, missing or failed result.
- **Development tasks.** Keep the ledger location and task ID. Recover a
  missing ID with `task-list` or `rule-history RULE_ID --name PROJECT_NAME`.
  History reports stored outcomes. Run `resume TASK_ID` for the live state.
  At `next=reconcile`, inspect the existing attempt before claiming more work.
  For a scheduled step, `task-brief TASK_ID ATTEMPT` recovers the pinned inputs.
- **Local Git reviews.** When requested, use `python3 -m runtime.vvkit local-start
  --repo ROOT --base REV` for committed changes or replace `--base REV` with
  `--staged` for the index. When an external acceptance document matters,
  bind it with `--criteria FILE`. For a managed development task, include
  `--task TASK_ID` and supply the original criteria or rules file as
  `--criteria FILE`. Use a stable document separate from the
  progress log. Keep the run ID, state location and private report location. Use `$vvkit-reviewing-code` for submission and the coordinator's
  explicit decision. When tests are in scope, use `$vvkit-verifying-changes`
  for the approved snapshot. Leave other scopes manual.
- **Interrupted work.** Reconcile running attempts before retrying. Resume
  a reported result at verification. Do not dispatch again on resume.
  A changed assignment needs fresh evidence. Report unavailable routes and
  scope gaps to the coordinator.

## The task loop

1. Read the task, boundaries and acceptance criteria. Use the execution detail
   appropriate to the selected guidance level.
2. Reproduce a bug or establish the expected failure before fixing it where
   feasible. Check the behavior with `$vvkit-writing-tests`.
3. Compare observations against the agreed outcome. Investigate mismatches with
   `$vvkit-debugging-systematically`. If the plan assumed something false, record
   the correction and its consequences.
4. Use `$vvkit-verifying-changes` and inspect the actual output. Record what ran,
   which cases executed, what failed and anything still unverified. Commit only
   under the applicable authorization using `$vvkit-committing-changes`.
5. Update progress through the selected state owner. Keep the starting revision
   for each task so review includes all its commits.

## Delegated tasks

- Follow `$vvkit-delegating-work` for route selection, access and handoffs.
  Provide only the authorized inputs the worker can actually access.
- Ask for a result with evidence or a precise blocker. The coordinator checks
  the claims before advancing. Keep one writer in each workspace.
- When a check fails, return the specific discrepancy. Bound retries and stop
  when the approach is no longer improving. Changing model, access or destination
  must stay within the authorized profile.

## Final review

Review the full task scope, including commits, pending changes and new files.
Use `$vvkit-reviewing-code` against the acceptance criteria and any rulings.
A separate pass by the author is self-review. State that limitation when
independence matters. Recheck affected behavior after fixes.

Report the outcome, verification gaps and consequential decisions. Retain managed
records for resume. Close manual progress according to the project's conventions.
