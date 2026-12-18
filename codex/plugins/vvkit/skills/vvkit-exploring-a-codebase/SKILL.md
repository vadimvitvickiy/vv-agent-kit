---
name: vvkit-exploring-a-codebase
description: "Use when starting work in an unfamiliar repository, when locating code across many files, or when a project's code map or architecture notes look stale."
---

# Exploring a codebase

**Scope:** Answer the requested question. A reference does not authorize edits,
delegation, external actions or integration. Return evidence and limits to the caller.

## Codex runtime

Load referenced skills by reading their SKILL.md. Surveyor, reviewer and runner
skills are role instructions, not registered agent types or enforced tool allowlists.
Delegate only when available and permitted. Inline analysis is not independent
review. Respect session, project and user limits; never override required approvals.
Claude hooks and plugin commands are not active in this package. Existing
`.claude/context/` paths refer to project documents, not Codex configuration.

**Live search is the primary tool.** Grep and glob read the code as it is now; every map is a
snapshot decaying since it was written. The evidence for repo maps is thin; the well-attested failure
is a stale map pointing confidently at code that moved. A map is a hint, never the truth.

## First contact with an existing product

For onboarding or a broad orientation, establish what the product does, who
uses it and which app, library or service is in scope. Use the brief, existing
product docs, manifests and active configuration. Distinguish shipping targets
from examples. For an SDK start at a public call and its host integration.

Follow one representative path as below. Locate its constraints, decision
record, nearest runnable check and diagnostic entry point. Note what is
confirmed, what is inferred and which missing fact changes the next decision.
Do not extrapolate a product-wide rule from one feature. On later changes
expand only into affected areas. For a known local task skip this orientation.

Return the shortest useful route into the product. A report request permits
no edits. During authorized setup link stable sources from project guidance;
leave inventories out and maintain feature knowledge as features change.

## Follow one behavior

- Start at the user action, incoming event or failing example. Check the feature
  note and relevant constraints. Use a map to find candidates, not to infer
  which implementation the target, flag or runtime actually selects.
- Follow the active path through the decision owner to the visible result and
  durable effects. Check other callers of the rule. For asynchronous work,
  trace the callback too: a correct write can still render the wrong result.
- Stop when you can predict a distinguishing example, name the affected callers
  and identify where to observe it. Expand only to resolve a remaining doubt.
  A local edit with a known owner does not need a repository survey.

## Match the tool to the question

| Situation | Approach |
|-|-|
| One to three lookups, target known | Search directly. A subagent's startup exceeds the task |
| Open-ended sweep across many files or naming conventions | Trace references inline or use delegation (`$vvkit-delegating-work`) for an authorized survey |
| "Where is X?" and unsure what X is called | Search by visible behavior, callers and related tests |
| You already know the file | Read it. Do not search first |
| How the codebase already solves this kind of problem | Inspect siblings and ownership; use a read-only architecture surveyor for an authorized survey |

## Keep context tied to a decision

Start with applicable instructions and the question that would change the next
edit. Locate a symbol or section first. Read its surrounding contract and one
real caller before expanding to siblings. Follow references selectively, not
all links in a feature note. Preserve exact constraints and exceptions.

For extensive output use local search or an available trusted index to locate
evidence. Check the index belongs to this project and revision. If stale or
unavailable, search locally. Do not send private inputs to an unapproved index.
Verify decisive excerpts in the active checkout. Keep a short finding,
source location, relevant revision and open doubt rather than the raw dump.
Reopen the source after a relevant edit, target change or contradiction. Stop
when more reading would not change the decision. No indexing service is required.

When context gets tight, drop raw output and duplicate explanations before
scope, permissions, invariants or unresolved decisions. After compaction verify
the current instruction scope and changed inputs; a summary is a pointer, not
new authority.

## History answers "why is this here"

| Question | Command |
|-|-|
| When did this string, flag or symbol appear or disappear? | `git log -S'<text>' --oneline` |
| How did this function change over time? | `git log -L :<function>:<file>` |
| Who last touched this line, in what change? | `git blame -w -C <file>` |
| Which change first broke this? | `git bisect run <predicate>` |

- **Blame names the last toucher, not the author of the logic.** A reformat resets it; `-w` ignores
  whitespace, `-C` follows code moved between files.
- **Bisect names the commit that exposed a defect, not always the one that introduced it** —
  diagnosis (`$vvkit-debugging-systematically`).
- Read the original decision and later changes. A commit explains the context
  at that revision, not necessarily the rule in force today.

## When a map or doc contradicts the code

Identify what the claim describes before deciding which evidence to trust.

| Question | Authority | On conflict |
|-|-|-|
| Where is the code? | Current files, build membership and wiring | Regenerate a stale map when authorized; never hand-edit generated output. |
| What happens now? | Reproduction on the relevant build and input, supported by reachable code | Separate observation from inference. A passing test may cover a different path. |
| What should happen? | Current approved requirement or product decision | Preserve the rule. Reproduce the discrepancy and treat it as a possible bug. |
| Why was it chosen? | Decision record and relevant history | Verify the rationale still applies. A commit title alone cannot settle policy. |

For example, correct a retired cache path, not the requirement that accounts
remain isolated. If intent is genuinely unsettled, show the competing outcomes
before changing policy. For read-only work report discrepancies without edits.

## When technical guidance conflicts

Check which target, version and configuration the guidance covers. Compare
its local instructions, build settings and a working sibling. Verify the disputed
point at that boundary, not by counting examples elsewhere. A compiler can
show that a convention cannot work here, not that a policy may be ignored.
Follow the applicable rule and flag the mismatch. If binding instructions
cannot both be satisfied, pause the affected decision and ask. Never treat a
technical workaround as approval to bypass a restriction.

## Verify before you assert

Before writing a convention into a document others will trust:

| Claim | Check |
|-|-|
| A dependency rule is respected | Find the policy, then check imports and manifest for violations |
| A component has shape X | Trace active wiring and compare representative callers within the claimed scope |
| A marker or prefix convention holds | Grep for it; count occurrences |
| A command builds or tests the project | Run only if safe and permitted; otherwise label it unverified |
| A target contains a directory | Ask the build system. **Never infer target membership from folder layout** |

A claim that fails its check gets reported, not written.

Optional when applicable and available: `$vvkit-architecture-surveyor`.

<!-- Generated from framework/; edit the source, not this file. -->
