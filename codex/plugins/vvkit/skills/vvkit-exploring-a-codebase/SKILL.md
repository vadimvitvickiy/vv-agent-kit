---
name: vvkit-exploring-a-codebase
description: "Use when starting work in an unfamiliar repository, when locating code across many files, or when a project's code map or architecture notes look stale."
---

# Exploring a codebase

In Solo mode perform surveys inline, including broad cross-module searches.
Keep the same model for analysis and implementation.

Paths under `.claude/context/` refer to project documents.

**Live search is the primary tool.** Grep and glob read the code as it is now; every map is a
snapshot decaying since it was written. The evidence for repo maps is thin; the well-attested failure
is a stale map pointing confidently at code that moved. A map is a hint, never the truth.

## Two artifacts, one hard line

Paths are what `$vvkit-onboard` scaffolds; elsewhere look for an `ARCHITECTURE.md`, `docs/`, or a
generated map.

| Artifact | Written by | Trust it for |
|-|-|-|
| A code map — `.agents/state/map.xml` after onboarding | a generator, never a human | Which types matter and roughly where they are |
| Architecture notes — `.claude/context/architecture.md` after onboarding | a human | Constraints and gotchas no amount of reading reveals |

A hand-written description of the directory tree is a liability: derivable, so duplicated, so it
drifts.

## Order

1. **The generated map**, if any — cheap, ranked by what is referenced.
2. **The architecture constraints**, if any — layering rules, frozen names, generated files. They are
   invisible in the file you edit.
3. **Then search** — the map says what matters; grep says where it is used today.

## Match the tool to the question

| Situation | Approach |
|-|-|
| Known file or symbol | Read the file or search for the symbol directly |
| Broad sweep across modules | Start with representative files. Use an authorized read-only worker if it improves coverage |
| Unfamiliar naming | Search callers, examples and related terms before narrowing the scope |
| How the codebase solves a similar problem | Apply `$vvkit-architecture-surveyor` inline or follow `$vvkit-delegating-work` for authorized delegation |

On anything large, locate the section before reading it whole.

## History answers "why is this here"

| Question | Command |
|-|-|
| When did this string, flag or symbol appear or disappear? | `git log -S'<text>' --oneline` |
| How did this function change over time? | `git log -L :<function>:<file>` |
| Who last touched this line, in what change? | `git blame -w -C <file>` |
| Which change first broke this? | Use `git bisect run <predicate>` only in an authorized isolated worktree |

- **Blame names the last toucher, not the author of the logic.** A reformat resets it; `-w` ignores
  whitespace, `-C` follows code moved between files.
- **Bisect names the commit that exposed a defect, not always the one that introduced it** —
  `$vvkit-debugging-systematically`.
- A commit message explaining a constraint beats the note that paraphrased it: it is dated and
  attached to the change that made it true.

## When a map or doc contradicts the code

Report the discrepancy. Distinguish current behavior from the intended
contract. In a read-only survey leave files unchanged. When a correction is
in scope, regenerate derived maps and edit human-maintained notes directly.

## Verify before you assert

Before writing a convention into a document others will trust:

| Claim | Check |
|-|-|
| A library is banned or required | Check written policy or enforcement. Imports alone only show usage |
| A component has shape X | Compare against the project's scaffold, or the newest examples |
| A marker or prefix convention holds | Grep for it; count occurrences |
| A command builds or tests the project | Run it |
| A target contains a directory | Ask the build system. **Never infer target membership from folder layout** |

A claim that fails its check gets reported, not written.
