---
description: Review a local change, staged files, a path or a branch without editing the implementation.
---

Use `vvkit:reviewing-code` for the judgment and report. This entry selects
scope only. A review request alone does not permit fixes or delegation.

| Argument | Scope |
|-|-|
| none | `git diff HEAD` plus relevant untracked files from `git status --short --untracked-files=all` |
| `--staged` | `git diff --cached` only |
| a branch name | `git diff <branch>...HEAD` only |
| a path | local change as above, limited to that path |

Confirm the reference exists. In an unborn repository inspect staged and
unstaged changes separately. Do not treat command failure as an empty diff.
Inspect new files in scope without staging them; exclude secrets and unrelated
files. If the selected scope is empty, stop. State any coverage limits.

Review inline unless a separate reader is authorized and available. For Swift,
use `vvkit-swift:swift-reviewer` when available. Cover other languages with
their applicable rules. For an authorized handoff use `vvkit:delegating-work`:
supply the read-only range or a private snapshot including relevant new files,
expected behavior and scope. No recursive reviewers. Never call the author's
own second pass independent. Return findings to the requester and stop.
