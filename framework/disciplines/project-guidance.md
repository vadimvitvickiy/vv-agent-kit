# Writing project instructions

**Reserve standing guidance for what matters before the first action.**
Keep local constraints at their narrowest
reliable scope. Name the trigger and path for optional material. Verify that a
fresh reader can resolve the link without the author's private context.

Use `AGENTS.md` as the project's shared rulebook and index. In an existing
project, preserve applicable instructions and link existing sources instead
of migrating policy without consent.

Keep unconditional rules in `AGENTS.md`. For scoped work state **when** a
rule applies and **which** relative link to follow: a project procedure
for how to perform the work, a document for what must hold and why. Distinguish
required reading from optional examples. Verify links from the owning file;
if a required source is missing, report the gap before depending on it.

## Make vvkit standing guidance

Propose an unconditional rule near the top of the shared project entry, not
an optional skill or a link under implementation only. Adapt the **Every
request** section of the [project template](../../templates/AGENTS.md):

- Apply vvkit before acting on each request, follow-up or resumed task,
  including explanations, planning, reviews and small corrections. Reuse the
  current methodology in context; follow the relevant procedure from the same
  kit. Project constraints and approval gates still apply.
- When available, give a verified portable path from the entry to a trusted
  kit's `framework/methodology.md` for readers without automatic delivery.
  The template assumes a Git root entry. Adapt the root lookup and relative
  path to the actual project and entry. Verify both from a nested directory;
  never search for a similarly named copy. If the layout isn't shared, require standing
  delivery and ask for the trusted kit location if absent. Never leave a
  placeholder, assume a personal path, copy the methodology or install a kit
  silently. If neither route works, report the gap before dependent work.
- Check that the client actually reads the entry, including from nested scopes.
  Test an ordinary request and a different follow-up without naming vvkit.
  Look for delivery or a real read **and** use of the relevant procedure and
  local constraints. Test the fallback separately with delivery off. Use an
  authorized isolated session or give the owner the check and mark it untested.
  A file, enabled plugin or agent's assertion alone is not evidence of use.

## Make the project contract discoverable

Link the approved rules for each relevant scope and explain where to find or
create a feature document. A fresh reader must be able to find both from the
project entry without this conversation. Use the existing documentation layout.

For each binding rule state where it applies, what must or must not happen,
why, and how to verify it. Distinguish requirements from examples and advice.
Only project owners can approve new policy or exceptions. Propose uncertain
rules rather than promoting observed patterns to mandates. A shared discipline
explains how to reason; it cannot replace a stricter local constraint.

## Choose one home for each decision

| Need | Use |
|---|---|
| Always applicable constraint or permission | Project entry, scoped to where it applies |
| Architectural responsibility or dependency direction | Existing architecture guide, with the reason and permitted exceptions |
| Behavior and edge cases | [Feature document](knowledge.md), linked from the relevant index |
| Why a consequential choice was made | Project decision record, linked from the affected rule |
| One command | Verified invocation or link to its existing owner |
| Repeated local work requiring judgment | Project procedure |
| Deterministic work or enforceable invariant | Existing script, build or CI check; propose missing automation separately |

Use the smallest structure the team can maintain. A heading can be enough.
Do not replace a stricter local constraint with a generic guide. Before removing
a duplicate, confirm the destination covers the same scope and is available
to the team. Avoid private paths, session logs and machine-specific settings.

## When to document a local procedure

Trace a repeated task with project-specific choices, not just a command list.
Reuse or improve the current procedure before proposing a new one. With
approval, use the project's format and location. Give the entry a task trigger
and a relative path. Keep the procedure readable without automatic discovery:

- State inputs, applicable scope, prerequisites and permission limits.
- Explain which local decision changes the next action. Link existing commands,
  scripts and rules instead of copying them.
- Specify the observable result, common failure signs, safe recovery and when
  to stop. Never imply permission for a side effect from reading a procedure.

Trace the route from the project entry as a new reader. Check that it selects
the right target and explains how to distinguish success from a partial result.
If the process varies by subsystem, keep the differences local.

## Establish the engineering contract

The contract is the project's own documented answer to **how new work should
fit this system**. It can span existing sources or be a short section in the
entry. A dependency diagram, a list of tools or a summary in chat is not enough.

1. Compare the [investigated decisions](../references/project-investigation.md)
   against what a fresh reader can actually find. For each consequential gap
   identify the missing decision, its effect on a real change and where the
   answer belongs. Name the documents to keep, repair or create. Preserve
   accurate sources rather than producing parallel specifications.
2. Recover facts independently. For conflicting precedents or missing policy,
   present the choice in terms of **a change that would be implemented
   differently**. Supply evidence, recommend a direction, explain the cost
   and ask the owner to confirm, amend or defer it. Group related decisions.
   Do not ask for a tutorial on the codebase or approval of routine mechanics.
3. Once authorized, document the approved direction for new work: scope,
   responsibility, allowed and prohibited relationships, rationale, how to
   check it, permitted exceptions and when legacy code must be adapted.
   Link a reliable example or counterexample where useful. Mark unresolved
   choices as such, including who decides and which work depends on them.
   Approval to write documentation does not ratify an inferred rule.
4. Link these decisions from the project entry by task. Include the relevant
   engineering conventions, safe verification and diagnostic procedures,
   authority limits and route to feature requirements. Keep the decisions in
   the project, without references to private sessions or a kit installation.
   Maintain the contract when an approved design changes, not on every edit.

## Verify readiness

Starting only from project guidance, walk through a plausible new capability
and a change to an existing path. One scenario can cover both. Can a fresh
engineer identify the owner, dependencies and data flow, select a conforming
example over a conflicting precedent, handle failure, find a meaningful check
and know when approval is required? Cite the rule and the check, not just the
filename. If the answer depends on the onboarding discussion, it is missing.

For a running journey, can the reader [find the observation and cleanup path](verification.md#find-a-runnable-observation)
without guessing the destination or touching real user data?

Report readiness **for the scope checked**. Distinguish documented decisions
from actual tool execution. An undocumented or deferred boundary blocks a
readiness claim for that work, not unrelated changes. Name what remains,
who can resolve it and the next safe step. Missing optional tools alone do not
invalidate a working procedure. Never equate an installation with readiness.

## Maintain the contract with the change

Project guidance is a maintained part of the product. At the start of work,
identify the governing sources and who consumes them. Before review, ask:
**would following yesterday's instructions now produce the wrong result?**
Check the affected route even if no Markdown file is in the diff yet.

| If this changes | Reconcile in the same authorized change |
|---|---|
| Behavior, vocabulary or edge case | The owning [feature record](knowledge.md), examples and independent checks |
| Responsibility, dependency or exception | The approved rule, rationale, scope, permitted deviations and review checks |
| Tool, target, prerequisite, generation or diagnosis | The owning procedure, examples, expected output and relevant setup instructions |
| Location, replacement or retirement | The entry point, scoped references and incoming links; preserve significant decision history |

Repair verified facts within scope. When implementation violates an approved
rule, correct the implementation or report the violation; never weaken the
rule to make it match. Policy changes require owner authority. Record approved
changes at their source, marking replaced decisions superseded where needed.
If the authoritative record is external, inaccessible or outside permission,
report the exact update and owner needed. Do not fork it or claim it is current.
Prune superseded examples and obsolete entry links **after** checking their
consumers, including supported older versions. Replace competing instructions
with a pointer to the applicable owner; keep scoped exceptions and historical
rationale discoverable but out of the default route. A path missing from one
checkout is not proof of retirement. Keep accurate guidance unchanged.
Report unrelated debt separately.

Reopen the updated route from its entry. Check relative links, scope and
behavior against the active revision, including examples and safe commands
where permitted. Distinguish execution from static checks. A required update
that is still missing is a completion gap, even if the tests pass.
