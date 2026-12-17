---
name: vvkit-reflecting-on-changes
description: "Use when code has just been written or modified and the work is about to be reported as done \u2014 including work handed off by another agent."
---

# Reflecting on changes

In Solo mode stay on the active model. Revisit assumptions, inspect the
whole diff and record self-review evidence before running the final checks.

Check the work against the assignment before reporting completion. When
independent review is required, keep that separate under `$vvkit-reviewing-code`.

## Establish ownership

Use the starting revision and initial dirty state to identify task changes.
Include committed, staged, unstaged and untracked work. A clean checkout can
still contain a committed change. Preserve unrelated edits and staging decisions.
Report gaps when the starting state or ownership is uncertain.

## Review the result

Recheck decomposition, modularisation, SOLID, DRY and YAGNI. Remove speculative
layers, check ownership of shared rules and verify existing callers still work.
Use `$vvkit-applying-architecture-principles` if the right boundary is unclear.

Read the affected code in context. Look for missed requirements, broken
failure paths and unnecessary complexity. For documentation check claims and
links. For configuration verify the effective settings.

When authorized, fix issues within scope and recheck the result with
`$vvkit-verifying-changes`. In a read-only assignment, report findings without
editing. Stop when the checks cover the agreed outcome or further progress
requires a decision. State any remaining gaps.

For an ordered walkthrough or a mixed worktree, use
[the self-review checklist](references/self-review.md).
