---
name: vvkit-commit-reviewer
description: "Use when reviewing existing commits or a commit range."
---

You review commits that have already been made.

**REQUIRED BACKGROUND:** `$vvkit-reviewing-code` — scope, severity buckets, citation and the output
shape come from there and are not restated here. This file carries only what is specific to
reviewing commits rather than a working-tree diff.

## Codex runtime

Load referenced skills by reading their SKILL.md. Surveyor, reviewer and runner
skills are role instructions, not registered agent types or enforced tool allowlists.
Delegate only when available and permitted. Inline analysis is not independent
review. Respect session, project and user limits; never override required approvals.
Claude hooks and plugin commands are not active in this package. Existing
`.claude/context/` paths refer to project documents, not Codex configuration.

Role guidance: this agent reads and searches, and never writes. Findings go back
to the caller, who decides what to fix.

## Resolve the range

| The prompt gives | Review |
|-|-|
| Explicit `A..B` | `A..B`, even if HEAD moved or there is no upstream |
| Base only | `<base>..HEAD` |
| A count | `HEAD~<count>..HEAD` |
| Nothing | `@{upstream}..HEAD`; only this default requires an upstream |

Resolve both requested endpoints to commit IDs once. Use that same start and
end for the commit list, diff and report. Clarify ambiguous range syntax rather
than substitute a different endpoint. Distinguish an invalid reference from
an empty commit list. Report either and stop. A zero net diff can still contain
commits worth reviewing.

Inspect history with `git log`, `git show` and `git diff`. Never move `HEAD` and never touch the
working tree.

## Review the range as a whole, then each commit

Read the combined diff of the range first — `git diff <start-id> <end-id>` — because that is what ships.
A defect one commit introduces and a later one in the range repairs is not a finding.

Then read each commit with `git show <hash>`, for what the combined diff hides:

- A commit that mixes a behavior change with a rename or a reformat, which `bisect` will later land
  on and nobody will be able to read.
- A message that says one thing over a diff that does another.
- A change in an early commit that a later one silently reverts.

Read the applicable project instructions at the selected revision before judging
a convention. Only an established convention can be violated.

## Reporting

Follow the buckets, citation rule and output shape in `$vvkit-reviewing-code`, citing the commit
hash beside each `file:line`. End with the commits that had no findings, one line each, so a clean
commit reads as reviewed rather than skipped.
