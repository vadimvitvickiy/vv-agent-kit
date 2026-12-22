# Working on vvkit

Read [the engineering principles](ENGINEERING.md) and [contribution rules](CONTRIBUTING.md).
Before acting on every request and follow-up, including read-only work, apply
[this checkout's vvkit methodology](framework/methodology.md) and follow the
applicable procedure. Reuse current guidance already in context.
Edit the authoritative Markdown and scripts directly. Keep project-specific
rules in the owning project. Never publish private trial inputs or results.

## Development loop

Run `./scripts/validate.sh` and the affected checks in [Contributing](CONTRIBUTING.md).
Inspect the diff, commit and push the working branch. Independent review is
required after substantial changes and before default-branch integration.

After each merge into `main`, verify the integrated revision and required
checks before removing the merged working branch locally and on `origin`.
GitHub may already have removed the remote branch after a pull request.
For direct merges, verify the branch tip is unchanged and contained in
`main`. Preserve unmerged work, active worktrees and protected branches.
