---
name: writing-skills
description: Use when authoring or editing a skill, agent, command or hook for this kit, or when deciding whether a piece of guidance belongs in a skill at all.
---

# Writing skills

**A defect here is inherited silently by every project that installs the plugin.** Nothing checks a
skill against a compiler; the care taken writing it is the only guard.

## Edit the source

For this kit edit engineering decisions in `framework/`, not generated
`SKILL.md` copies. Discovery metadata belongs in `adapters/skills.json`.
Run `python3 scripts/build-codex.py` to update both distributions. Keep
host-specific mechanisms outside the neutral method.

## Does it belong in a skill?

| The guidance is | It belongs in |
|-|-|
| True in any repo, needed only for some tasks | a linked discipline |
| True in any repo, needed on literally every turn | the shared workflow entry; optional host routing only points to it |
| Specific to one repo | `templates/`, or a stack plugin's `templates/` and `rules/`, scaffolded in and owned by that repo |
| A rule that must hold whether or not the model cooperates | an enforceable project check or supported hook |
| A task with its own context window and a narrow tool set | an agent |

**Does this text stay true in another repo?** A target or scheme name, a script path, a module
layout, a ticket prefix, a branch rule, a CI job name — each means you are writing a template.

## The cost of discovery

- A description competes with other triggers. Route by the decision and
  requested deliverable. Extend an existing owner before adding a new skill.
- Put the essential rule first. Do not assume that a host preloads the body,
  retains it after compaction, or applies a particular listing limit.
- Leave detail in linked references. When calling another discipline, name
  the evidence it returns and where work resumes. Avoid mandatory load cycles.

## Body style

- **H1, then the load-bearing rule in bold**, one or two sentences.
- **Sections of short bullets.** Each bullet is the rule; the reason follows in a clause only where it
  is not obvious. No narrative paragraphs, no recap at the end.
- Keep every measured number and named failure — that is what changes behavior. Cut the prose around
  it.
- Tables for decisions (situation → action); checklists for multi-step gates; code blocks only for
  commands and shapes the agent copies.

## The description contract

Third person. Starts with `Use when`. **Triggering conditions only.**

- A description that summarizes the procedure gets substituted for the body: the agent believes it
  has the rule and never opens the file. The superpowers plugin reports a description saying "code
  review between tasks" producing one review where the body required two.
- Anthropic's examples pair what with when; this kit keeps triggers only.

```yaml
# No — narrates the workflow, so it becomes the workflow
description: Reviews the diff, dispatches a reviewer per language, then reports findings by severity.

# Yes — states only when to reach for it
description: Use when reading a diff or pull request for defects, or when acting as the reviewer on a change you did not write.
```

- Use the words someone would actually use, including the *situation* — "a test fails", "behavior
  does not match expectation". Undertriggering is the common failure.
- Primary case first: entries are capped, and the tail is cut.

## Naming

- Neutral skills: verb-first gerunds — `writing-tests`. Stack skills: stack prefix — `swift-testing`,
  in `plugins/<stack>/skills/`, invoked as `vvkit-swift:swift-testing`. Plugins install per project; a
  single plugin skill cannot be hidden.
- **`name` equals the directory.** A mismatch makes a cross-reference that looks right and resolves to
  nothing.
- A stack skill opens with `**REQUIRED BACKGROUND:** vvkit:<neutral-skill>` and does not restate it.
  Restated rules drift until two contradict in front of a user.

## Earning a claim

- Every assertion has a measured number or a named failure behind it. "Prefer small functions" is
  already believed; "200 owners produced 209 initialisations and 201 distinct objects" changes the next
  action.
- Can't say how you know it: it is filler, and filler makes agents skim. Say where a number comes from,
  and whether measured or reported.
- Plain emphasis. Anthropic advises dialing back "CRITICAL" and "MUST"; current models overreact.

## Splitting into `references/`

- Move out material over ~100 lines, or needed by a minority of invocations — a field table, an API
  surface, a long example.
- **Link by plain relative path, never `@`**, which loads it whenever the skill loads.
- A reference over 100 lines opens with a table of contents; references stay one level deep. Agents
  preview with `head`. The validator checks the contents rule.
- Name the interpreter for bundled scripts — `bash scripts/tool.sh`. Packagers can strip the
  executable bit.
- Frontmatter fields and the validator's rules: `references/frontmatter.md`.

## Before shipping

- Identify the decision a reader could get wrong. Trace it with the revised
  guidance and a contrasting case where the rule should not apply. If a
  behavior trial is necessary, obtain authorization before dispatch or spend.
  Do not report editorial checks as measured agent effectiveness.
- Check references, applicable project validators, version and generated
  artifacts. Verify installed revisions only where supported. Separate
  release status from the source change.
