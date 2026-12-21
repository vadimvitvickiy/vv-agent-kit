# Adopting vvkit in an existing product

Start with [the method](../START.md) and [the adoption workflow](../framework/workflows/adopt.md).
The product owns its policy. Adoption helps a team find, decide and maintain
that policy. It is not a request to rework the application.

[Personal setup](../integrations/README.md#portable-installation) makes the
methodology available to one engineer. It does not establish a team policy.
For a single request, a reader can use the trusted Markdown entry directly.
For a project with established guidance, use [reconciliation](../framework/workflows/adopt.md#vvkit-reconcile)
to audit a specific area without repeating full onboarding.

## First use

`vvkit init` selects [full onboarding](../framework/workflows/adopt.md#vvkit-init).
Start in the product or component you want to configure. The first response
should let you choose a useful subset, for example: “Keep our existing build
commands. Repair the stale architecture link and add the proposed local lint
configuration. No package installation, editor changes or hooks.” Only the
selected changes are in scope. Ask for the entry point, safe first check and
any prerequisites still missing. Repeat initialization to check for drift.

## Recover an architecture without inventing policy

Use [arc42 building blocks](https://docs.arc42.org/section-5/) for ownership
and dependencies, [runtime scenarios](https://docs.arc42.org/section-6/) for
actual calls and failure paths, and [crosscutting concepts](https://docs.arc42.org/section-8/)
for decisions that must be consistent across features. These views answer
different questions. A permitted dependency does not establish who should
coordinate a write. A test double shows a substitution point, not permission
to change the production lifetime. Compare both with intent and exceptions.

[Architecture decisions](https://docs.arc42.org/section-9/) and
[Nygard's decision records](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions)
support recording consequential choices with context and consequences, and
retaining superseded decisions. Keep rules at their existing authority, not
in a second handbook. Use the [outline](../templates/context/architecture.md)
only for real gaps; the [readiness check](../framework/disciplines/project-guidance.md#verify-readiness)
is whether another contributor can make a conforming change without the chat.

## Maintaining existing guidance

A changed build target can invalidate the setup instructions, a scoped test
procedure and a troubleshooting example. Repair those with the target change.
A new dependency in a prohibited direction is different: fix the violation
or request an exception. Do not edit the architecture to bless it. Neither
case requires a project-wide rewrite.

For broader cleanup, `vvkit reconcile` audits existing routes without starting
tool installation. Compare the candidate repair with real consumers. Moving a
local instruction to the root, for example, might accidentally apply a rule to
other products. Preserve scope or leave the duplicated text until both readers
can reach the replacement. Recheck affected links and examples after changes.

## Pick the result you need

**Investigate:** “Inspect the order service. Show how a cancellation reaches the
customer, compare the two entry points, and propose any missing rules. Read only.”

A useful answer might say: “The public route checks eligibility before writing;
the import route writes directly. The published rule covers public requests only.
I found no approved import exception or requirement. Should imports use the same
eligibility rule? I recommend yes for new records, but replaying historical data
may need different semantics.” Give actual file and decision references. Do not
turn this hypothetical recommendation into policy.

**Adopt:** “Merge the confirmed constraints into project guidance. Link the
existing procedure and decision record. Leave disputed rules for my review.”

Keep the route short: `AGENTS.md` → scoped rule → existing decision or procedure.
For instance, a scoped rule can say “Before changing an import, follow the
import procedure and verify the resulting record against the approved contract.”
Link the actual contract and procedure, not generic examples. Reuse an existing
entry; [the template](../templates/AGENTS.md) is only a starting point for a
missing one. If the project already provides this route, report it and stop.

**Reconcile:** “Our build entry moved. Check the affected guidance, update
stale references, and report any unverified invocations.” Check the destination,
update its authoritative procedure and repair incoming links. Do not refresh
unrelated features or claim a command ran when it was only inspected.

## What the eight adoption decisions implement

| Concern | Decision and source |
|---|---|
| Product investigation | [Explore](../framework/disciplines/exploration.md) the active target; expand only where needed. [C4](https://c4model.com/diagrams) uses different levels of detail for different audiences. No mandatory diagrams. |
| Architecture recovery | [Trace and contrast](../framework/references/project-investigation.md) real operations, informed by [arc42 runtime scenarios](https://docs.arc42.org/section-6/). [Git history](https://git-scm.com/docs/git-log) helps explain changes but cannot authorize a rule. |
| Contract | [Classify evidence](../framework/workflows/adopt.md) before proposing a rule. Preserve superseded decisions as advocated by [Nygard](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions). Approval belongs to the project. |
| Knowledge structure | [Project guidance](../framework/disciplines/project-guidance.md) separates rules, procedures and rationale by reader need, following [Diátaxis](https://diataxis.fr/). Preserve nested instructions. |
| Feature lifecycle | [Maintain one behavioral authority](../framework/disciplines/knowledge.md) per feature on first touch and through moves, splits and retirement. Retain the reason, not a transcript. |
| Local procedures | [Select procedures](../framework/disciplines/project-guidance.md) requiring recurring local judgment. Use ordinary links from the rulebook. |
| Unified adoption | [One workflow](../framework/workflows/adopt.md) serves every reader. |
| Maintenance | [Reconcile affected guidance before review](../framework/workflows/change.md), consistent with [Google's review guidance](https://google.github.io/eng-practices/review/reviewer/looking-for.html). Unchanged evidence should require no edits. |

## Optional stack onboarding

Use the [stack catalog](../stacks/README.md) to select capabilities independently.
For example, an Xcode project with working build scripts but missing test support
can adopt just the helpers. Verify test target membership and reuse its existing
build commands. Copying an entire directory would obscure the project-specific
choices and make the next reconciliation harder.

## Completion check

Can a fresh reader find the applicable rule, its authority and limits, where
feature intent lives, and how to perform and verify the work? If a conflict
remains, identify who must decide and what is blocked. A missing decision is
not a reason to block unrelated work or silently convert a suggestion to a rule.
