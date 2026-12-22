# Adopt or reconcile a project

Leave a fresh engineer able to find the rules, procedures and intent for a
real change. Do not redesign the product or document the whole repository.

## vvkit init

`vvkit init` starts a conversation in the current project. Do not execute it
recursively, initialize Git, or assume a blank project. First **investigate**
using the sections below. Include the stack assessment and offers even when
no tools were explicitly requested. Return one concise, evidence-backed setup
proposal **before writing or installing anything**:

- **Lead with the project engineering contract.** Read the actual scoped rules,
  decisions and architecture, not just headings. Follow the [investigation](../references/project-investigation.md)
  and [contract assessment](../disciplines/project-guidance.md#establish-the-engineering-contract).
  Resolve entry links and preserve scoped rules. Contrast actual operations
  with the approved constraints, citing the sources. For existing guidance
  include the [repair assessment](#vvkit-reconcile) where relevant.
  State whether the existing documentation is sufficient for new work, partial
  or absent, and why. For an empty or ambiguous target clarify only missing scope.
- **Propose the documentation explicitly.** Where incomplete, make creating
  or reconciling the project entry and architectural guidance the primary
  setup option. Name the files or sections and decisions each will cover.
  Ask which proposed rules the owner approves and separately whether to write
  them. If sufficient, show the existing route instead of proposing churn.
  Project-wide decisions belong in onboarding; feature details can grow on
  first touch. Do not postpone the architecture until the first feature.
- **Every request.** Check [standing use](../disciplines/project-guidance.md#make-vvkit-standing-guidance).
  Propose the shared entry rule and a viable delivery or fallback route if
  missing. Separate approval of the rule from changes to client settings.
  Report verified coverage separately from documentation readiness.
- **Stacks and tools.** Consult the bundled `stacks/README.md` and matching
  onboarding guides. Compare scripts, CI, manifests and local tool availability
  per component. Distinguish declared, installed, configured and actually
  verified. Don't execute project scripts, fetch dependencies or expose secrets
  during assessment. For unsupported stacks use existing project practices.
  If the catalog isn't available, say so and don't guess its contents.
- **Readiness for the first change.** Identify where requirements and durable
  decisions belong. On one representative path, trace an approved rule to
  its [observable expectation](../disciplines/knowledge.md#behavioral-contract),
  responsible boundary and check, or name the missing link. Keep shared
  invariants at their project authority; do not backfill feature records.
  For a running outcome, [trace a runnable observation](../disciplines/verification.md#find-a-runnable-observation)
  on that same path. Do not launch, seed or reset a product during assessment.
  Identify how to build, test and diagnose a change, safe test data
  and environments, generated files, review and delivery permissions. Check
  local prerequisites and private output paths without reading credential
  values. Say which feature document governs the example or propose how to
  close that gap on first touch. Name missing evidence, not just present tools.
- **Offer choices.** Recommend the smallest useful setup, not every available
  option. Separate blockers from optional improvements. Group optional tools
  by capability; let the owner select individual tools. Before approval, give
  destinations, dependencies, effects and checks for the selected options.
  Separate project files from machine installs or configuration. Include
  guidance-only and no-change choices. Stop until the owner selects.

On selection, recheck scope, revision and collisions. Treat only selected
items as authorized, subject to project approvals. Use **Adopt** or **Reconcile**
for guidance and the stack procedure for approved tooling. Keep machine-wide
changes, network installs, hooks and permissions separate from file changes.
If interrupted, inspect actual state before retrying. Complete the route check
below, reporting what was applied, declined, pending or unverified. Rerunning
`vvkit init` reassesses the current project; it is not a reset or upgrade.

## vvkit reconcile

For an existing project, `vvkit reconcile` starts a **read-only guidance
review**, not another installation. Use the affected area when specified;
otherwise begin at the shared entry and follow the important task routes.
Name the scope checked and what remains unexamined. Do not run this broad
review during routine feature work.

- When checking the entry, include [standing use](../disciplines/project-guidance.md#make-vvkit-standing-guidance)
  and whether scoped overrides or moved kit paths break it.
- Trace current instructions, scoped overrides, architecture and feature
  records to their owners. Look for contradictions, stale procedures, broken
  links, missing decisions, obsolete examples, duplicates and gaps in scope.
  Verify claims against active manifests, scripts, checks, decisions and
  real callers. A file's age alone is not evidence that it is wrong.
- Show the consequence and evidence for each material finding, the precise
  source to fix and a proposed repair. Separate factual corrections and
  organization from changes of policy. Do not resolve conflicting authorities
  by popularity. Ask the owner only where authority or intent is unclear.
- Offer the smallest useful repair set and stop until authorized. Respect
  read-only requests. If explicitly asked to fix a defined scope, proceed
  within that authority and existing approval rules. Keep setup and unrelated
  changes out. Leave clean projects unchanged.
- Apply [maintenance](../disciplines/project-guidance.md#maintain-the-contract-with-the-change)
  to selected items. Consolidate only after checking who reads each copy,
  scope, required visibility and incoming links. Preserve history, approvals,
  exceptions, nested rules and working discovery paths. Never replace a
  local decision with framework defaults or bulk rewrite by template.
  Verify the repaired routes below and report unresolved items separately.

## Choose the authorized outcome

- **Investigate** for a report or proposal. Read only. Stop with findings,
  candidate rules and owner questions, even if a fix appears obvious.
- **Adopt** for authorized setup. Fill verified gaps in existing guidance.
- **Reconcile** for maintenance. Start from what changed or is disputed;
  repair stale facts and links within scope, not the entire documentation set.
  A request to check for drift alone is read-only.

Use the narrowest authorized outcome. None grants permission to install tools,
change permissions, introduce a directory layout, modify product code or
publish changes. Resolve links before writes; ask before editing through a
shared, external or ambiguous target. Preserve nested and scoped rules.

## Understand before proposing

Confirm the target revision and build entry before drawing conclusions from
files on disk. Keep evidence from other revisions separate.

Use [exploration](../disciplines/exploration.md) to distinguish current facts
from approved intent. If authorities conflict, use the [requirements
investigation](../roles/requirements-investigator.md) inline or as a separately
authorized handoff. For adoption or an unfamiliar architecture, follow the
[product investigation](../references/project-investigation.md). For a local
repair check only affected claims and consumers.

Classify each consequential finding by its authority, not by popularity:

| Finding | What to do |
|---|---|
| Required | Cite the approved constraint and scope. Preserve it even if violated. |
| Convention | Describe the practice and where observed. Do not turn it into a mandate. |
| Exception | Identify its approval and limits. Do not extend it to unrelated work. |
| Technical debt | Identify the confirmed mismatch and intended direction. Do not prescribe it as precedent. |
| Unresolved | Name the conflicting evidence or missing authority. Do not guess. |

For a proposed rule give its scope, evidence, reason, trade-off and how to
check compliance. Group consequential owner decisions into one request with
a recommendation. Only an authorized decision establishes new mandatory policy
or exceptions. Keep proposals out of binding instructions until approved;
continue unrelated authorized work. For investigation, **stop here**.

## Optional tooling

Keep project rules separate from tool installation. For initialization or requested tooling,
identify the target component, preserve working commands and select only
missing capabilities. Use the `stacks/README.md` catalog relative to the kit
root, not a similarly named file in the project. Do not infer consent to install or replace tools.

## Establish and check the route

1. For authorized onboarding, establish the [engineering contract](../disciplines/project-guidance.md#establish-the-engineering-contract)
   in project-owned documentation accessible from `AGENTS.md` or the existing
   authoritative entry. If edits are declined, preserve current files. Report
   only demonstrated gaps; a sufficient existing contract needs no rewrite.
   Do not substitute scripts for the contract or duplicate existing authority.
2. Establish where [feature knowledge](../disciplines/knowledge.md) lives and
   how to maintain it on first touch. Reuse existing records. No bulk backfill.
3. [Verify readiness](../disciplines/project-guidance.md#verify-readiness)
   from the resulting project entry, not the proposal. Check links from their
   owners and verify commands only when safe and permitted. For targeted
   reconciliation, recheck only the affected decisions and routes. For a new
   or repaired standing rule, check [actual use](../disciplines/project-guidance.md#make-vvkit-standing-guidance)
   or explicitly report which clients and routes remain unverified.
4. Inspect the diff for duplicated rules, changed authority, overwritten local
   guidance or unrelated setup. With unchanged evidence a second pass should
   produce no edits. Report what changed, where to start, pending decisions and
   remaining gaps. Stop; adoption is not authorization to implement a feature.
