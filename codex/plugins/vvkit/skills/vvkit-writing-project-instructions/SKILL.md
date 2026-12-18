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

## What goes where

| Content | Home |
|-|-|
| Facts only this repo knows — how to build, run, test it | the applicable project guidance |
| Constraints invisible in the file being edited — layering rules, generated files, frozen names | the applicable project guidance |
| Standing preferences about how to respond | the applicable project guidance |
| A discipline needed only for a certain kind of work | an on-demand guide |
| A rule that must hold whether or not the model cooperates | a project check or supported hook |
| Anything an available guide already states | a one-line reference, never a copy |

Test for moving something out: **would it still make sense in a different repo?** Then it is a
discipline, paid for on every turn to be relevant on a few.

## Never duplicate an available guide

- A rule in both places is forked, not reinforced. When the copies drift, the always-on one wins.
- Replace the copy with a reference:

  - **Testing:** testing (`$vvkit-writing-tests`) for whether a test is owed, the Swift testing guide for how to write one.
  - **Debugging:** diagnosis (`$vvkit-debugging-systematically`) — trace to origin before proposing a fix.

- **Before removing a rule, confirm the guide states it.** A rule with no home gets migrated first;
  deleting it because it "feels covered" is how a convention silently stops being followed. A
  portable rule with no home is a missing guide.

## Keep what is genuinely always-on

- The repo's build, test and lint commands — they save a discovery pass every session.
- Constraints broken by the very edit that would trigger the skill.
- Output and tone preferences.
- Anything a hook depends on the reader knowing.

## Shape

- Short sections with headings, so a reader skips what does not apply.
- Rules as rules, with the reason where it is not obvious — a reason generalises to the case the rule
  did not spell out.
- Plain statements. Emphasis everywhere marks nothing.

<!-- Generated from framework/; edit the source, not this file. -->
