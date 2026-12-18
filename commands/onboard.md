---
description: Set up project guidance around an existing repository, with optional tooling and layout.
---

Follow `vvkit:adopting-projects` for investigation, authorized guidance changes
and reconciliation. Pass through the requested scope. For a report only, stop
with findings. For ordinary adoption, use `templates/AGENTS.md` only as a
starting point for a missing entry; omit unused placeholders. Preserve existing
host instructions. A requested Claude entry can point to the shared rules.

Stop after the shared workflow unless additional setup was explicitly selected.
The following options are independent. Report their effects and remaining gaps
alongside the shared workflow's findings.

## Optional stack setup

Each stack is its own plugin, with its pack data in `plugins/<stack>/pack.json`. List them and
identify each whose `detect` globs match. Require explicit selection before installation.

Stack plugins are installed per project, so only the confirmed stacks get one. Install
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

## Optional layout

Use only selected entries. Reuse existing locations instead of duplicating them.

```
.claude/settings.json          only explicitly selected plugin entries or project variables; never seed permissions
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
file, and say in the report that approval is still outstanding if it is.

**Never overwrite an existing config.** If one is present, show the diff and ask.

**Source files copied from a pack still need target membership.** `TestSupport/` is Swift source: SPM
picks it up from the directory, but an Xcode project does not — the files exist on disk and compile
into nothing until they are added to the test target. Do not add them by editing the `.xcodeproj`;
say plainly in the report that the files were copied and which target they must join. Verify membership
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

## Optional scripts

Prefer working project commands. Only if requested, use `/vvkit:scripts`.
Explain that adding an executable test script activates the Stop reminder.

## Optional ignore rules

Merge only needed patterns from `templates/gitignore.fragment`. Preserve
tracked content and shared skills. Check effective ignore rules before placing
private notes. Do not silently change existing repository ignore policy.

## Additional setup report

- Files written, skipped, and backed up.
- Any hook dropped for a missing prerequisite.
- Any pack source copied but not yet compiled — `TestSupport/` on an Xcode project — naming the
  target it has to join. Copied and unreferenced looks identical to installed.
- Any MCP server written to `.mcp.json` and not yet approved. Unapproved and absent look identical
  from the repo.
- Where to start the next change, and what remains unverified. Skip empty report sections.
