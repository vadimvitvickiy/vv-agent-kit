---
name: vvkit-reflecting-on-changes
description: "Use when preparing to report your own changes as complete or after revising them in response to feedback."
---

# Reflecting on changes

**Scope:** Answer the requested question. A reference does not authorize edits,
delegation, external actions or integration. Return evidence and limits to the caller.

## Codex runtime

Load referenced skills by reading their SKILL.md. Surveyor, reviewer and runner
skills are role instructions, not registered agent types or enforced tool allowlists.
Delegate only when available and permitted. Inline analysis is not independent
review. Respect session, project and user limits; never override required approvals.
Claude hooks and plugin commands are not active in this package. Existing
`.claude/context/` paths refer to project documents, not Codex configuration.

**The first version that works is rarely the one to keep.** It carries the scaffolding of how it was
found. Read it once more as a reader, not its author. This does not replace an independent review —
review (`$vvkit-reviewing-code`).

## Review the requested change, not the staging area

- Compare with the starting revision and initial working tree. In Git check
  status, staged and unstaged diffs, new files and any commits made for the
  task. Staging is neither approval nor proof of authorship. Do not disturb
  unrelated edits or change the index to simplify review.
- Read each affected hunk with its enclosing contract and relevant callers.
  Expand to the full file when needed to judge ownership or side effects.
  For guidance and configuration, check consumers and any generated copies.
- For a read-only request report findings. If ownership is unclear, flag the
  ambiguity instead of editing someone else's work.

## Check ownership before polishing

For a boundary change, trace the implemented path against the design (`$vvkit-designing-changes`).
Name the consumer protected from change and check its actual dependencies.
Look for a removed substitution point, a lost identity, or policy moved into
an adapter that would have to be copied into its replacement. Check who can
write each fact when results arrive out of order. Correct concrete regressions
before simplifying; a green suite does not establish architectural compatibility.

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

- Within authorized edits, fix concrete issues in your own changes.
- **Report instead of fixing** anything that changes behavior or lies outside your lines — those are
  the human's decisions.
- Re-run the loop over what the fixes changed; a fix is new code.
- **A pass that finds nothing ends the loop** — say so in one line.
- **Three passes is the cap.** Still improving on the third means a shape problem; say what keeps
  recurring.
- Every pass that changed code gets its checks re-run — verification (`$vvkit-verifying-changes`). An untested
  simplification is an untested behavior change.

## Before reporting done

- [ ] The actual task diff, including new files, was inspected after edits
- [ ] Remaining concerns and limits on coverage are explicit
- [ ] Other contributors' changes and staging choices are intact
- [ ] Applicable checks cover the final change

<!-- Generated from framework/; edit the source, not this file. -->
