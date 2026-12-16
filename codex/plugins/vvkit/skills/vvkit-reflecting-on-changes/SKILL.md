---
name: vvkit-reflecting-on-changes
description: "Use when code has just been written or modified and the work is about to be reported as done \u2014 including work handed off by another agent."
---

# Reflecting on changes

**The first version that works is rarely the one to keep.** It carries the scaffolding of how it was
found. Read it once more as a reader, not its author. This does not replace an independent review —
`$vvkit-reviewing-code`.

## Codex runtime

Load referenced skills by reading their SKILL.md. Surveyor, reviewer and runner
skills are role instructions, not registered agent types or enforced tool allowlists.
Use a generic subagent only when delegation is available and permitted; otherwise
perform the role inline. Follow the active session's model, context and permission
rules. User authorization takes precedence over imported workflow approval gates.
Claude hooks and plugin commands are not active in this package. Existing
`.claude/context/` paths refer to project documents, not Codex configuration.

## Scope the review to the assignment

- Identify the starting revision, initial dirty paths and work owned by this task.
  Compare the starting revision to HEAD for committed work. Inspect staged, unstaged
  and untracked files too. Use the task record to separate overlapping user edits.
- With the optional pilot installed in a checkout, `python3 -m runtime.vvkit scope
  --repo "$root" --base "$base"` lists candidate paths locally. It cannot infer ownership.
- Read the affected files in context. If the starting state is unknown, report the
  coverage gap. Preserve unrelated changes and the user's staging decisions.
- For a documentation-only change, check the claims and links. For configuration,
  verify the effective settings. A clean working tree can still contain a committed change.

```bash
git diff "$base" HEAD
git diff --cached
git diff
git ls-files --others --exclude-standard
```

## What to look for, in order

1. **Subtraction.** Could the change remove something instead of adding? A requirement bolted onto
   the old shape, where reshaping it would have needed less code.
2. **Simplification.** Repeated lines that are a loop or helper; a variable used once and named no
   better than its expression; a conditional an early return flattens; a hand-rolled version of
   something the language or project has.
3. **Readability.** Nesting past three levels; a name that needs its comment. Shorter is not the
   goal — a pass that only makes code denser made it worse.
4. **Dead code.** Unused variables, imports, parameters, functions; commented-out attempts.
5. **Failure paths.** An error swallowed at a boundary; outside input reaching a query, shell or path
   unchecked.
6. **Waste.** An allocation in a loop; two passes where one does.
7. **Counterfeit values.** Your data hand-built into a type another part of the system owns, to
   reuse a function. Give that function a sibling that takes your type.

Leave alone what is only taste, and what the project does consistently another way.

## Fix, then look again

- Fix in place. Noting an improvement and leaving the code hands the reader work you already did.
- **Report instead of fixing** anything that changes behavior or lies outside your lines — those are
  the human's decisions.
- Re-run the loop over what the fixes changed; a fix is new code.
- **A pass that finds nothing ends the loop** — say so in one line.
- **Three passes is the cap.** Still improving on the third means a shape problem; say what keeps
  recurring.
- Every pass that changed code gets its checks re-run — `$vvkit-verifying-changes`. An untested
  simplification is an untested behavior change.

## Before reporting done

- [ ] Every changed file was read whole, after the last edit
- [ ] The last pass found nothing, or the cap was reached and said so
- [ ] All task changes were covered or gaps reported, with unrelated edits preserved
- [ ] Tests were re-run after the last pass that changed code
