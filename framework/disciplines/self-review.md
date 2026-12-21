# Reflecting on changes

**The first version that works is rarely the one to keep.** It carries the scaffolding of how it was
found. Read it once more as a reader, not its author. This does not replace an independent review —
[review](review.md).

## Review the requested change, not the staging area

- Compare with the starting revision and initial working tree. In Git check
  status, staged and unstaged diffs, new files and any commits made for the
  task. Staging is neither approval nor proof of authorship. Do not disturb
  unrelated edits or change the index to simplify review.
- Read each affected hunk with its enclosing contract and relevant callers.
  Expand to the full file when needed to judge ownership or side effects.
  Check the [impact on project guidance](project-guidance.md#maintain-the-contract-with-the-change),
  including consumers and generated copies, even for code-only diffs.
- For a read-only request report findings. If ownership is unclear, flag the
  ambiguity instead of editing someone else's work.

## Check the implemented design

For changed boundaries, compare the actual dependencies and behavior with the
[design](design.md) and the project’s documented architecture. Check that responsibilities remain coherent and that
unaffected consumers retain their guarantees. Explain or correct discrepancies;
passing tests alone do not establish this. [Compare guarantees before and after](review.md#check-the-guarantee-not-just-the-pass),
including changes to the checks themselves. Do not justify a weaker check
with the implementation it is meant to challenge.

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
- Every pass that changed code gets its checks re-run — [verification](verification.md). An untested
  simplification is an untested behavior change.

## Before reporting done

- [ ] The actual task diff, including new files, was inspected after edits
- [ ] Remaining concerns and limits on coverage are explicit
- [ ] Other contributors' changes and staging choices are intact
- [ ] Applicable checks cover the final change
