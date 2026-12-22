# vvkit hardening and adoption

This is the active maintainer plan. The [research](research/09-synthesis.md)
and [framework plan](framework-completion.md) explain earlier decisions, not
current tasks or project policy. At each checkpoint compare the change with
its intended outcome, inspect what stayed unchanged and record evidence and
remaining limits. Stop when the decision is supported.

## Released baseline: v1.6.1 (36d6e99)

Independent review and CI completed for this release. The evidence covers
that revision, not future changes. [Engineering principles](../ENGINEERING.md)
remain authoritative. Source coverage is not proof of consistent agent use.

| Research question | Shipped decision | Remaining evidence or action |
|---|---|---|
| 1. Architecture | Shared methodology, optional client adapters | Check installation provenance, not just file presence |
| 2. Understanding products | Investigate an existing path before setup | Check recovery after project drift |
| 3. Living requirements | Keep approved intent separate from observations | Exercise supersession across changes |
| 4. Refactoring | Protect callers; restructure only for a demonstrated need | Compare isolation changes with local display fixes |
| 5. Behavioral tests | Challenge checks with plausible wrong outcomes | Retain checks that reject defects without fixing implementation shape |
| 6. Diagnostics | Distinguish attempts from effects | Demonstrate failed write versus lost reply |
| 7. Runtime | Qualify claims by observation boundary | Verify a running journey including reopen |
| 8. Effectiveness | Small decision-specific comparisons | No general productivity or routing claim |
| [Contracts and specialists](research/10-behavioral-contracts-and-specialists.md) | Behavioral contracts and optional briefs | Separation has not earned automatic dispatch |

## Work in order

1. **Installation reliability.** Reconcile history; inventory local native and
   portable delivery; preview safe updates. Preserve settings, working versions
   and trust. Report unsupported transitions rather than guessing. Then check
   recovery across sessions separately from configuration.
2. **Runtime and diagnostics.** Inventory existing observation and reset tools
   during adoption. Connect failure diagnosis to a reproducible user journey;
   start with Swift. Stop when the outcome can be observed independently or
   the missing capability is identified.
3. **Continuity.** Exercise changes, reversals and resumption. A fresh reader
   should recover current decisions without treating stale progress as policy.
4. **Simplification.** Remove duplicate guidance and measure discovery failures
   during ordinary work. Automate only repeated failures with a reliable check.

Prefer deterministic fixtures. Do not build an orchestration service, require
a registry of every requirement or expand roles to compensate for missing
activation. Keep client settings, trial data and credentials out of the repo.
