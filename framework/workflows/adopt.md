# Adopt or reconcile a project

Leave a fresh engineer able to find the rules, procedures and intent for a
real change. Do not redesign the product or document the whole repository.

## vvkit init

`vvkit init` starts a conversation in the current project. Do not execute it
recursively, initialize Git, or assume a blank project. First **investigate**
using the sections below. Include the stack assessment and offers even when
no tools were explicitly requested. Return one concise, evidence-backed setup
proposal **before writing or installing anything**:

- **Project and existing rules.** Identify the active revision, products and
  build entry points. Inspect root and scoped instructions, linked architecture,
  decisions, feature records, contribution rules and enforced checks. Resolve
  symlinks. Read the actual rules, not just filenames or headings. Report
  concrete architectural constraints with their source paths, distinguishing
  approved policy from patterns in the code. Show how a real operation and a
  contrasting path respect or challenge them. For an
  empty or ambiguous target ask only for the missing scope; never invent rules.
- **Stacks and tools.** Consult the bundled `stacks/README.md` and matching
  onboarding guides. Compare scripts, CI, manifests and local tool availability
  per component. Distinguish declared, installed, configured and actually
  verified. Don't execute project scripts, fetch dependencies or expose secrets
  during assessment. For unsupported stacks use existing project practices.
  If the catalog isn't available, say so and don't guess its contents.
- **Readiness for the first change.** Identify where requirements and durable
  decisions belong, how to build, test and diagnose a change, safe test data
  and environments, generated files, review and delivery permissions. Check
  local prerequisites and private output paths without reading credential
  values. Say which feature document governs the example or propose how to
  close that gap on first touch. Name missing evidence, not just present tools.
- **Offer choices.** Recommend the smallest useful setup, not every available
  option. Separate blockers from optional improvements. Offer to install
  missing stack tools individually, distinguishing project files from machine
  installs or configuration. Give the destination, dependencies, effects and a way to
  check each change. Include guidance-only and no-change choices. If nothing
  is missing, explain why no installation is needed. Group only unresolved
  decisions and ask which options to apply. Stop here until the user selects.

On selection, recheck scope, revision and collisions. Treat only selected
items as authorized, subject to project approvals. Use **Adopt** or **Reconcile**
for guidance and the stack procedure for approved tooling. Keep machine-wide
changes, network installs, hooks and permissions separate from file changes.
If interrupted, inspect actual state before retrying. Complete the route check
below, reporting what was applied, declined, pending or unverified. Rerunning
`vvkit init` reassesses the current project; it is not a reset or upgrade.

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
from approved intent. For adoption or an unfamiliar architecture, follow the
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

1. Use [project guidance](../disciplines/project-guidance.md) to merge the
   smallest useful change in `AGENTS.md` or the existing authoritative entry.
   Link scoped rules and procedures by task. Do not fork another source of truth.
2. Establish where [feature knowledge](../disciplines/knowledge.md) lives and
   how to maintain it on first touch. Reuse existing records. No bulk backfill.
3. From the project entry, follow one real task to its applicable constraint,
   feature intent, working procedure and way to check the result. Resolve links
   relative to their owner. Verify commands only when safe and permitted;
   label missing or unverified pieces. A missing mandatory source is a gap,
   not permission to improvise. Check that the route works without private notes.
4. Inspect the diff for duplicated rules, changed authority, overwritten local
   guidance or unrelated setup. With unchanged evidence a second pass should
   produce no edits. Report what changed, where to start, pending decisions and
   remaining gaps. Stop; adoption is not authorization to implement a feature.
