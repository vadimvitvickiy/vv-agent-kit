---
description: Refresh the generated code map and reconcile the hand-written architecture constraints against the code.
---

Use `vvkit:exploring-a-codebase` for product discovery. Respect the requested
scope. For orientation only, inspect without changing files. A generated map
and a maintained description of constraints serve different purposes.

## 1. Locate the active path

For a requested refresh, use the project's existing map generator when present
and trusted. If absent, use local search and target wiring. Do not generate
scripts or install hooks to answer an exploration question. An optional map
is an index, not proof of behavior. Never edit generated output by hand.

## 2. Reconcile relevant constraints

Use the current project's architecture or feature notes if available. If absent,
report the relevant constraint and uncertainty without imposing a directory.

| Claim | Verify by |
|-|-|
| A layering or dependency rule | The manifest, plus a grep for imports that would invert it |
| A frozen name | That the name still appears where the doc says, and the reason still holds |
| A generated-file entry | The generator config still names it as an output |
| A name mismatch | Both names still exist |
| Known drift | Re-count it. Drift gets fixed, and a fixed item left in the doc sends people looking for a bug that is gone |

Apply `vvkit:exploring-a-codebase` to disagreements. Correct stale descriptions
within scope. Report violated constraints with evidence; do not rewrite a rule
because the implementation breaks it. Preserve rationale and open questions.

## 3. Report

Give the verified entry, owner, effect and the nearest check. Separate factual
corrections from suspected violations. Note unavailable evidence or incomplete
map coverage and the next useful location, if any.
