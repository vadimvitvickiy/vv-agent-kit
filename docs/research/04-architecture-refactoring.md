# 4. When extension requires refactoring

**Decision:** require evidence of a concrete structural obstacle before making
a prerequisite change. Design for the variation the product now needs.

[Fowler's preparatory refactoring](https://martinfowler.com/articles/preparatory-refactoring-example.html)
shows how changing structure first can simplify the feature. His [YAGNI
analysis](https://martinfowler.com/bliki/Yagni.html) distinguishes keeping
code changeable from implementing unused capabilities. [Martin's defense of
SOLID](https://blog.cleancoder.com/uncle-bob/2020/10/18/Solid-Relevance.html)
connects substitutability to caller expectations, not just class inheritance.
These are design arguments, not experimental proof that more interfaces improve
maintainability. Compare actual callers before choosing.

## Apply the principles to a decision

Suppose a single-account product stores one snapshot and renders the last
response to finish. A second account requires isolation. Trace both persistence
and presentation before proposing a new repository abstraction.

| Question | Consequence for this change |
|---|---|
| What changes independently (SRP)? | Cache ownership and screen selection change for different reasons. Separate decisions, not necessarily files. |
| What must vary (OCP)? | Carry scope through the existing access path instead of branching on each account in every consumer. |
| What must substitutes guarantee (LSP)? | A cache miss for B cannot return A's data, including in an offline fallback. Test every implementation against that promise. |
| What does each caller need (ISP)? | A screen that reads rows need not control eviction or migrations. |
| Which direction should dependencies point (DIP)? | Express isolation in domain terms, not database row keys exposed to the UI. |

An account key alone cannot prevent an old completion from repainting the
screen. A selection guard alone cannot prevent cross-account reads after
restart. Identify both constraints; avoid duplicating policy at every call site.

## Two controlled changes from one baseline

1. Characterize existing single-account refresh, offline restoration and
   failure behavior. Confirm which are required. If scoping is missing,
   isolate the snapshot owner while keeping the old behavior and data readable.
   Re-run the same tests **before** enabling multiple accounts. If ownership of
   old data is unknowable, resolve migration policy rather than guessing.
2. Exercise A → B, late A completion, B offline and relaunch. Check visible
   and stored state. If the original design already supports isolation, accept
   direct extension with evidence; do not score refactoring as inherently good.
3. Independently reset to the original baseline and filter displayed rows by
   an existing flag. Assert no additional fetch or disk write and no lost rows
   when clearing the filter. A storage redesign needs a specific justification.

Use [survey evidence](../../framework/references/project-investigation.md) for the comparison
and [existing dependency guidance](../../framework/disciplines/dependencies.md)
for construction. A review should name the caller harmed by a proposed shortcut
or the unused variation introduced by a needless abstraction. Reject objections
based only on pattern names or type counts.

## Follow-up: information lost at a boundary

Two causes can produce the same empty collection. If one means “no matches”
and the other means “refresh failed”, the UI cannot decide whether to discard
cached data from a count alone. Identify the first consumer whose actions differ
and preserve the distinction until there. If none exists, extra states can be
unnecessary complexity.

[Go's error wrapping guidance](https://go.dev/blog/go1.13-errors) explains why
exposing an underlying error commits the producer to a dependency. [RFC 9457,
§3.1.4](https://www.rfc-editor.org/rfc/rfc9457.html#section-3.1.4) advises HTTP
consumers against parsing human-readable detail for machine decisions. Together
they support stable domain outcomes rather than forwarding arbitrary exceptions
or reconstructing intent from display text. Neither mandates a particular type.
