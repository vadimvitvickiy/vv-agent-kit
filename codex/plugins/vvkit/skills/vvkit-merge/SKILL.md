---
name: vvkit-merge
description: "Use when explicitly asked to merge a finished branch and clean up its worktree."
---

Finish a branch: commit what is staged, bring the base into it, verify the result, merge it into
the base, and clean up. Plain git throughout, in a linked worktree or in the main checkout.

## Codex runtime

Load referenced skills by reading their SKILL.md. Surveyor, reviewer and runner
skills are role instructions, not registered agent types or enforced tool allowlists.
Delegate only when available and permitted. Inline analysis is not independent
review. Respect session, project and user limits; never override required approvals.
Claude hooks and plugin commands are not active in this package. Existing
`.claude/context/` paths refer to project documents, not Codex configuration.

**REQUIRED BACKGROUND:** `$vvkit-committing-changes` for the commit message and the rules for
integrating a finished branch, and `$vvkit-resolving-conflicts` for step 2. Typing this command is
the explicit request to commit and to merge that the first skill waits for.

**Arguments:** use the arguments in the user request.

| Argument | Effect |
|-|-|
| a branch name | Merge that branch rather than the current one. Run every git command below with `-C` on the worktree that has it checked out |
| `--into <base>` | The base branch to merge into |
| `--rebase` | Linear history: rebase onto the base and fast-forward it, with no merge commit |
| `--keep`, `-k` | Merge, and leave the branch and its worktree in place |
| `--no-verify`, `-n` | Skip only optional pre-merge test execution; never bypass required checks or review |

## 1. Commit

Confirm the selected branch is not the base before making a commit.

Commit the staged changes, following the repository's own convention. Skip this when nothing is
staged. Unstaged files are left alone: staging is the human's statement of what belongs in the
commit.

Before combining histories, require a clean candidate checkout including
untracked inputs. Stop on unrelated edits. Never stash, discard or stage them.

## 2. Bring the base into the branch

The base is `--into` when given. Otherwise it is the repository's default branch — the target of
`git symbolic-ref --short refs/remotes/origin/HEAD` without its `origin/` prefix, or whichever of
`main` and `master` exists when that ref is unset. Say which base you are using. When the branch
*is* the base, stop: there is nothing to merge.

Use the **local** base — no `git fetch`, and not `origin/<base>`. Step 4 moves the local base, and
syncing with the remote one leaves out whatever the local base holds that the remote lacks.

Conflicts are resolved here, on the branch, so the base's checkout is never left half-merged. Read
what the base did since the fork point first, as `$vvkit-resolving-conflicts` describes.

```bash
git -c merge.conflictStyle=zdiff3 merge --no-commit --no-ff <base>
```

`--no-commit` holds the merge open even when it is clean. Resolve any conflicts, then bring stale
code up to whatever the other side refactored — the grep in `$vvkit-resolving-conflicts` — and only
then `git commit --no-edit`. The fixes land in the merge commit, which is the first commit where
both sides exist.

When the base has not moved since the fork point, git reports `Already up to date` and there is no
merge commit to make.

With `--rebase`, this step is `$vvkit-rebase <base>` instead.

## 3. Pin the candidate and verify

Record the base commit, candidate HEAD and its tree ID after step 2. Confirm
the base is an ancestor of the candidate. Check `git status --porcelain --untracked-files=all` succeeds and is empty. Exclude stale ignored inputs.
Stop if you cannot tie verification to that committed tree.

Run the full suite here. Stop on failure or missing required evidence. Only
when explicitly requested and allowed by project policy, `--no-verify` may
omit optional pre-merge tests. Report skipped checks as unverified. All other
steps still apply.

## Mandatory integration checks (all modes)

Before integrating into the default branch, confirm independent review of the
actual change per `$vvkit-reviewing-code`, including meaningful conflict fixes.
If missing, request it within permissions and stop with review pending. A
passing suite or self-review cannot substitute for it.

## 4. Merge into the base

Find where the base is checked out:

```bash
git worktree list --porcelain
```

If the base has no checkout, ask where to check it out and stop.
Immediately before updating the base, check both tips still match their
recorded IDs, both checkouts are clean, and the destination is
on the intended base. Stop on dirty state. If either tip moved, repeat from
step 2 and renew affected checks and review. Use the recorded candidate ID:

| | Run |
|-|-|
| Default | `git -C <base-worktree> merge --no-ff --no-edit <candidate-id>` |
| `--rebase` | `git -C <base-worktree> merge --ff-only <candidate-id>` |

Step 2 already put the base inside the branch, so this merge has nothing left to conflict on.
`--no-ff` records the branch as one merge on the base's first-parent line, which is what
`git revert -m 1` and `git log --first-parent` work with.

Never force an update.

Confirm the resulting base tree equals the recorded candidate tree. Verify
the integrated result per `$vvkit-committing-changes` before cleanup. On a
mismatch, missing results or failure, report it and keep both worktrees and
branches. Do not automatically reset shared state.

## 5. Clean up

Skip this with `--keep`.

When the branch lives in a linked worktree, remove the worktree from the base's worktree and then
delete the branch:

```bash
git -C <base-worktree> worktree remove <branch-worktree>
git -C <base-worktree> branch -d <branch>
```

`worktree remove` refuses when the worktree holds modified or untracked files. Those files exist
nowhere else: list them and ask whether to commit, move or delete them. Never `--force`, and never
`branch -D`.

Build caches keyed by the worktree's path live outside it and outlive it, unread by anything. Remove
them too, as the stack's build skill describes.

When this session is running inside the worktree being removed, leave it through the harness's own
worktree tool where there is one, and tell the human the directory is gone. When the branch lives in
the main checkout, switch to the base before deleting it.

Remove only a worktree this work created. Anything else belongs to whoever made it.
