# Committing changes

**The diff shows what changed. Everything you write is for the why.**

## Ground rules

- **The repo's convention wins.** Read `git log --oneline -20` first; follow its prefixes, types,
  case and trailers. What follows is the default where it has none.
- **Never commit or push unasked.** `git add`, `git commit` and `git push` wait for an explicit
  request. "Finish the feature" is not one.
- **Check the branch first.** On `main` or `master`, branch — unless history shows the project commits
  there directly with no merges or PRs, and the human asked. Then say so.
- **One logical change per commit.** A rename mixed with a behavior change makes `bisect` land on an
  unreadable diff — [diagnosis](diagnosis.md).

## Subject line

```
<type>(<optional scope>): <description>
```

- **Imperative:** completes "If applied, this commit will ___". `add retry`, not `added`.
- **~50 characters, never past 72.** No trailing period.
- **Lowercase after the colon**, unless a proper noun or identifier.
- Scope is a noun naming a section of the codebase: `fix(parser):`.

| Type | For |
|-|-|
| `feat` | A capability the codebase did not have |
| `fix` | A defect repaired |
| `refactor` | Behavior identical, structure different |
| `perf` | Behavior identical, measurably faster or smaller |
| `test` | Tests added or changed, with no production change |
| `docs` | Documentation only |
| `build`, `ci` | Build system, dependencies, pipeline |
| `chore` | Housekeeping that fits nothing above |

Really both `feat` and `fix` means really two commits.

## Body

- Blank line after the subject, **wrapped at 72** — `git log` indents four spaces, so 72 fits 80
  columns.
- In order: **what was wrong or missing**; **why this approach**, and the alternative rejected — the
  most useful sentence for whoever revisits it; **what a reader would find surprising** — a measured
  number, a constraint found partway, a deliberate temporary workaround.
- Omit the body when the subject says it all. Ceremony on trivial commits trains readers to skip
  bodies.
- Breaking changes: `feat!:`, or a `BREAKING CHANGE: <what breaks>` footer. Footers are
  `Token: value`, one per line, at the end.

## Pull request

- **Title:** subject-line rules, and **readable with no other context** — it shows in release notes
  and merge queues. `fix: race in session cleanup that returned 502s under load`, not `Fix bug`.
- **Description**, in order:
  1. **What changed** — grouped by area, not file. Name the entry point to start reading from.
  2. **Why** — the problem, and the approach chosen over which alternative.
  3. **What was verified** — commands run and what they said — [verification](verification.md). "Tests
     pass" without a command is an assertion.
  4. **Out of scope** — deferred work, and what a reviewer would otherwise flag as missing.
- Call out what needs a human decision: a schema change, a new dependency, a user-visible behavior
  change, a deliberate workaround.
- **Keep it reviewable.** Past ~400 changed lines reviewers find fewer defects per line. Split it, or
  say why not and point at the parts that deserve attention.

## Choose the outcome first

Confirm the requested action and its base before preparing a candidate. If
undecided, offer to keep the branch, prepare a pull request or integrate it.
Stop for the choice. Drafting a PR does not authorize pushing, opening a
browser or submitting it. Keep unrelated work intact.

For **every merge or rebase**, pin both tips and [compare both histories](conflicts.md)
**before** combining them. Afterward check moved responsibilities, old names,
changed defaults and affected callers even if Git reported no conflicts.
[Verify the resulting tree](verification.md), not just the input branch.

## Rebase a branch

- Require a clean worktree on the intended branch and no operation in progress.
  Never stash implicitly. Distinguish a local target from a remote one. Fetch
  only the requested remote when permitted; do not silently substitute its tip
  for a local base. Record the original branch tip and resolved target.
- If commits were published, explain the rewrite and confirm authority before
  proceeding. A rebase does not authorize a push or force update.
- Replay onto the pinned target. Resolve only understood conflicts. If intent
  is unclear, stop; use `git rebase --abort` to restore the starting state only
  for your own operation when no intervening work would be lost. Never abort
  someone else's rebase. Report the target, replayed or dropped commits,
  adaptations, verification results and any recovery still needed.

## Integrate a finished branch

Before a default-branch merge, require [independent review](review.md) of
both tips' actual integration result including conflict fixes. A test waiver
never waives review. Verify the pinned candidate tree from clean inputs with
the project suite. Stop on failure. Immediately before integration confirm
both tips are unchanged and both worktrees clean. On movement or dirty state,
stop and refresh affected checks and review before proceeding. Confirm the
integrated tree matches the verified tree before cleanup.

- A local merge is verified by the suite on the merged result before anything is deleted; on failure
  the branch and worktree stay. A PR keeps its worktree for review fixes.
- **Discard only when asked in so many words**, after the human confirms the exact list: branch,
  commits, worktree.
- Worktree removal refused over uncommitted files: those files exist nowhere else — show them and ask.
  Never `--force` on your own.
- A rejected push means the remote moved: investigate; force-push only on explicit request.
- Remove only worktrees you created.

## Never

- AI attribution, unless the project's instructions or its history's trailers carry it.
- A ticket id in code comments — a PR footer is its home.
- "misc fixes", "wip", "address feedback" as a final message.
- A description restating the diff file by file.

## Before opening

- [ ] The subject completes "If applied, this commit will ___"
- [ ] Each commit is one logical change
- [ ] The body says why, not what
- [ ] The title reads correctly with no other context
- [ ] The description names what was verified, with the command
- [ ] The diff is small enough to review, or the split is explained
