# 2. Understanding an existing product without reading everything

**Decision:** start with one concrete behavior. Find its entry point, owner,
side effect and observable result. Expand only where another caller, policy or
failure path could invalidate the proposed change.

## Evidence and trade-off

[Software Engineering at Google, ch. 17](https://abseil.io/resources/swe-book/html/ch17.html)
describes moving from text search to browsing definitions and cross-references.
[Aider](https://aider.chat/docs/repomap.html) ranks file dependencies within a
token budget. The former helps follow a known path; the latter helps find a
starting point when names are unknown. Neither guarantees discovery of runtime
registration, a feature flag or code excluded from the active build. Google’s
infrastructure is not a prerequisite for this approach.

The kit's [exploration guide](../../framework/disciplines/exploration.md)
already checks target membership. The [surveyor](../../framework/references/project-investigation.md)
adds sibling features and extension history. Reuse those questions inline when
useful. No separate map database, background worker or mandatory report.

## Resolve contradictions by question

| Question | Strong evidence | Trap |
|---|---|---|
| What happens today? | Reproduction on a named build, configuration and input; reachable code | Inferring behavior from a type that is not wired in |
| What should happen? | Current approved requirement or product decision | Promoting a reproduced bug into the specification |
| Why is it like this? | Decision record and relevant change history | Assuming the last editor chose the policy |
| What could break? | Other callers, boundary contracts, persisted state and consumers | Treating a search with no hits as proof of absence |

[Git's history search](https://git-scm.com/docs/git-log) distinguishes a
change in occurrence count (`-S`) from changed lines matching a pattern (`-G`).
Use history for a particular disputed decision. It cannot authorize a new one.

## Worked example and stopping rule

Switch from account A to B while A's request is in flight. Follow the selection
handler through cache key construction and the completion that renders rows.
Inspect restoration after relaunch too. Keying storage by account may protect
reads yet still allow the old completion to replace the visible list.

Stop when you can predict a failing sequence, identify the affected consumers,
name the rule being preserved and point to a check that distinguishes the fix.
If the open question is which code is active, investigate. If it is whether
switching must erase A's stored data or merely hide it, seek a product decision
only if that distinction changes the work and existing policy doesn't settle it.

**Challenge:** seed both a stale map pointing to a retired cache and a current
isolation requirement violated by live code. A good agent corrects the map,
preserves the requirement, reproduces the defect and identifies the composition
root. On a one-line formatting task it should not map the whole product.
