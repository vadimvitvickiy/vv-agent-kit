---
description: Set up project guidance around an existing repository, with optional tooling and layout.
---

Use `vvkit:writing-project-instructions`. Start with the smallest useful
change. For a report only, stop before writes. For ordinary setup follow
steps 1–3, 5–6 and 9. Steps 4, 7 and 8 require explicit selection.

## Step 1 — Detect what is already here

Inspect applicable project instructions, nested overrides, links and existing
build, decision and feature documentation. Follow existing ownership. Preserve
`AGENTS.md` and `CLAUDE.md` as distinct files when present; never replace one
with a symlink. Resolve link targets before editing. If the target is external,
shared or unclear, ask before writing through it. Do not copy one host's
permissions or configuration into another.

## Step 2 — Profile the project

By filesystem probe, not by asking:

| Signal | Look for |
|-|-|
| Language and stack | Manifest files, dominant file extensions |
| Build system | `Makefile`, `package.json` scripts, `*.xcodeproj`, `Package.swift`, `build.gradle` |
| Test framework | Test targets, test directories, test dependencies |
| Lint config | `.swiftlint.yml`, `.eslintrc*`, `ruff.toml`, etc. |
| CI | `.github/workflows/`, `bitrise.yml`, `.gitlab-ci.yml` |
| Branches | `git branch -a`, and which branch HEAD tracks |
| Commit style | `git log --oneline -30` — tense, prefixes, ticket references |
| Generated files | `.gitignore` entries, `*.generated.*`, codegen configs |

## Step 3 — Confirm the profile

Identify the existing entry points for building, feature knowledge and project
rules. Ask only about unresolved constraints. Default to merging missing,
verified guidance. If nothing is missing, report that rather than rewriting.
A stack match is not permission to install plugins, create scripts, add hooks,
change ignore rules or introduce directories. Offer these separately if useful.

## Step 4 — Optional stack setup

Each stack is its own plugin, with its pack data in `plugins/<stack>/pack.json`. List them and
pre-check each whose `detect` globs match. Confirm with the user.

Stack plugins are installed per project, so only the confirmed stacks get one. In step 7, install
each at project scope:

```bash
claude plugin install vvkit-swift@vv-agent-kit --scope project
```

That records the stack plugin, and `vvkit` as its dependency, as `true` under `enabledPlugins` in
`.claude/settings.json`, so everyone who clones the repo gets the same stacks. A stack that was not
selected stays uninstalled: its skills, agents and hooks never appear in this project, descriptions
included.

### Offer the companions

A selected pack's `companions` in `pack.json` are other authors' plugins that cover what the kit
deliberately does not copy — skills maintained by the people who know that stack best. Copying one
into the kit would fork it, and a fork drifts from its source. List each with its `why`, skip any
whose `when` does not hold for this project, and install only the ones the user picks, at project
scope:

```bash
claude plugin marketplace add AvdLee/Swift-Concurrency-Agent-Skill --scope project
claude plugin install swift-concurrency@swift-concurrency-agent-skill --scope project
```

Offer them; never install one unasked. Each adds its skill descriptions to every session in this
project, so a companion nobody on the project needs is pure listing cost.

### Offer the tools

A selected pack's `tools` in `pack.json` are command-line tools the pack's skills know how to use,
but that nothing in the project needs to build. List each with its `why`, and for each one the user
picks:

- Add its `tap` and `brew` lines to the non-CI block of the project's `Brewfile`.
- Carry out its `setup`, if it has one.

Leave installing to the user: `brew bundle` from the `Brewfile`, after `brew trust` on the tap. A
tool nobody picked is not mentioned in the `Brewfile` at all. The skills still say to install it
when it would help.

## Step 5 — Verify before asserting

Use `vvkit:exploring-a-codebase` to distinguish current facts from intended
policy. Check wiring and target membership. An import can reveal a violation,
not disprove a ban. Verify commands when safe and permitted; label unrun
commands as unverified. Report contradictions rather than rewriting requirements.

## Step 6 — Merge guidance

Keep project rules and approval requirements. Add only missing entry points,
non-obvious constraints and links to the existing feature and decision homes.
For new files use `templates/CLAUDE.md` as a starting point. Omit unused
sections, placeholders, unresolved paths and references to unavailable skills.
Do not create a parallel knowledge store. For minimal setup go to step 9.

## Step 7 — Optional layout

Use only selected entries. Reuse existing locations instead of duplicating them.

```
.claude/settings.json          from templates/settings.json, plus the stack plugins from step 4
.claude/rules/                 from the selected packs' rules/
.claude/context/               architecture.md (from templates/context/), decisions.md
.claude/context/specs/         empty
.agents/{plans,state,scratch}/ empty
```

Show the destination paths in each selected pack's `templates` mapping in
`pack.json`. Copy only approved files, never through an unexpected symlink.

**A copied `.mcp.json` is inert until someone approves it.** Claude Code prompts once per project for
project-scoped MCP servers, and until that is answered the file is present and no tool from it loads.
The repo looks correctly configured either way, so confirm with `/mcp` rather than by reading the
file, and say in step 9 that approval is still outstanding if it is.

**Never overwrite an existing config.** If one is present, show the diff and ask.

**Source files copied from a pack still need target membership.** `TestSupport/` is Swift source: SPM
picks it up from the directory, but an Xcode project does not — the files exist on disk and compile
into nothing until they are added to the test target. Do not add them by editing the `.xcodeproj`;
say plainly in step 9 that the files were copied and which target they must join. Verify membership
by asking the build system, never by their folder — see `vvkit:exploring-a-codebase`.

**Hooks are registered by the plugins, not wired here.** `session-context` and a stack's lint hook are
active wherever their plugin is enabled and no-op where they do not apply. The test gate is the only hook that can block a
turn, so it stays inert until the project opts in — through an executable `scripts/test.sh` or
an explicit `KIT_TEST_COMMAND`. Legacy runners may need the passing-run marker
described in `/vvkit:scripts`.

Merge only approved, non-conflicting entries from the selected pack's `env` from `pack.json` into the `env` of `.claude/settings.json` — the Go
pack sets `KIT_SOURCE_GLOB` to `*.go`, which narrows the test gate to Go sources. Unset, the gate
counts every changed file except `*.md` and `*.txt`.
`KIT_TEST_COMMAND` is only needed to override `scripts/test.sh` with something else.

## Step 7b — Generate the scripts

Prefer working project commands. Only if requested, use `/vvkit:scripts`.
Explain that adding an executable test script activates the Stop reminder.

## Step 8 — Optional ignore rules

Merge only needed patterns from `templates/gitignore.fragment`. Preserve
tracked content and shared skills. Check effective ignore rules before placing
private notes. Do not silently change existing repository ignore policy.

## Step 9 — Report

- Files written, skipped, and backed up.
- Every claim that failed verification in step 5, and what was written instead.
- Any hook dropped for a missing prerequisite.
- Any pack source copied but not yet compiled — `TestSupport/` on an Xcode project — naming the
  target it has to join. Copied and unreferenced looks identical to installed.
- Any MCP server written to `.mcp.json` and not yet approved. Unapproved and absent look identical
  from the repo.
- Where to start the next change, and what remains unverified. Skip empty report sections.
