---
name: vvkit-writing-project-instructions
description: "Use when creating or editing a project instruction file, when it has grown long, or when a rule in it also exists in an installed skill."
---

# Writing project instructions

**Scope:** Answer the requested question. A reference does not authorize edits,
delegation, external actions or integration. Return evidence and limits to the caller.

## Codex runtime

Load referenced skills by reading their SKILL.md. Surveyor, reviewer and runner
skills are role instructions, not registered agent types or enforced tool allowlists.
Delegate only when available and permitted. Inline analysis is not independent
review. Respect session, project and user limits; never override required approvals.
Claude hooks and plugin commands are not active in this package. Existing
`.claude/context/` paths refer to project documents, not Codex configuration.

**Reserve standing guidance for what matters before the first action.** Hosts
load different files at different times. Keep local constraints at their narrowest
reliable scope. Name the trigger and path for optional material. Verify that a
fresh reader can resolve the link without the author's private context.

Use `AGENTS.md` as the project's shared rulebook and index. In an existing
project, preserve applicable instructions and link existing sources instead
of migrating policy without consent. Host entry files can point to it while
retaining host-specific constraints. No plugin is required.

Keep unconditional rules in `AGENTS.md`. For scoped work state **when** a
rule applies and **which** relative link the agent must follow: a project skill
for how to perform the work, a document for what must hold and why. Distinguish
required reading from optional examples. Verify links from the owning file;
if a required source is missing, report the gap before depending on it.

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
| Behavior and edge cases | Feature document (`$vvkit-capturing-decisions`), linked from the relevant index |
| Why a consequential choice was made | Project decision record, linked from the affected rule |
| One command | Verified invocation or link to its existing owner |
| Repeated local work requiring judgment | Project skill or procedural guide |
| Deterministic work or enforceable invariant | Existing script, build or CI check; propose missing automation separately |

Use the smallest structure the team can maintain. A heading can be enough.
Do not replace a stricter local constraint with a generic guide. Before removing
a duplicate, confirm the destination covers the same scope and is available
to the team. Avoid private paths, session logs and machine-specific settings.

## When a procedure deserves a local skill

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

<!-- Generated from framework/; edit the source, not this file. -->
