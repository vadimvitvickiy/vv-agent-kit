# Working on vv-agent-kit

This repo ships a portable workflow with optional host adapters: `vvkit` at the root holds the neutral tier, and
each stack is a plugin under `plugins/<stack>/` that a project installs when it uses that stack. Its content is instructions for agents, so a defect here is
silently inherited by every project that installs it.

## Before every commit

```bash
./scripts/validate.sh
claude plugin validate .
```

Both must exit 0. `validate.sh` covers the semantic rules; `claude plugin validate` is the same
structural check the community marketplace runs on submission. Not `--strict`: it turns the CLI's
warning about this file — a plugin-root `CLAUDE.md` is not shipped as context, which is intended —
into a failure.

Exit 0 is required. If a change touches `validate.sh` itself, also run
`./scripts/validate.sh tests/fixtures` and confirm it still exits 1 with ten violations — a
validator that passes everything is worse than none.

## The content rule

Everything answers one question: **does this text stay true in another repo?**

Yes → `framework/` for shared engineering guidance. Edit `adapters/skills.json` for discovery.
Run `python3 scripts/build-codex.py` to refresh generated skills and Codex packages.
Host-specific skills, agents, commands and hooks stay with their plugin. No → `templates/`, or a
stack plugin's `templates/` and `rules/`.

A repo-specific fact in a skill is the defect this kit exists to prevent. If you find yourself
writing a target name, a script path, a scheme, or a ticket prefix into a skill, it belongs in a
template instead.

## Skill authoring

- `name` matches the containing directory exactly. Lowercase, numbers, hyphens.
- `description` is third person, starts with `Use when`, and states **triggering conditions only**.
  Never summarize the skill's workflow — a description that narrates the process becomes a shortcut
  agents take *instead of* reading the body. This is enforced by the validator, imperfectly; the
  judgment is still yours.
- Neutral skills are verb-first gerunds (`writing-tests`) and live in `skills/`. Stack skills are
  prefixed (`swift-testing`) and live in their stack's plugin, `plugins/<stack>/skills/`.
- A stack skill opens with `**REQUIRED BACKGROUND:** vvkit:<neutral-skill>` and does not restate that
  skill's content.
- Heavy reference material (100+ lines) goes in `references/` beside the `SKILL.md`, linked by a
  plain path — never with `@`, which force-loads it and burns context before it's needed.

## Development loop

Complete this loop after every change in this repository:

1. Bump the version for each plugin whose shipped content changed. Regenerate the Codex packages
   with `python3 scripts/build-codex.py` when their sources change.
2. Run the pre-commit validation above and the relevant tests, then commit and push.
3. Refresh the local Claude marketplace with `claude plugin marketplace update vv-agent-kit` and
   update the installed kit plugins with `claude plugin update <name>@vv-agent-kit`.
4. Refresh the local Codex marketplace and each installed kit plugin using the
   [Codex update commands](codex/README.md#development-and-updates). Preserve each plugin's
   scope and enabled state when updating either client.
5. Verify the installed versions with `claude plugin list` and
   `codex plugin list --marketplace vv-agent-kit-codex --json`.

## Hooks

Registered at plugin level in `hooks/hooks.json`. A bare `hooks/*.sh` with no manifest is **not
discovered** — the directory looks correct and does nothing.

`${CLAUDE_PLUGIN_ROOT}` resolves only inside that manifest. It does **not** resolve in a project's
`.claude/settings.json`, where there is no plugin context — wiring a hook that way silently produces
a bare `/hooks/...` path.

A hook that can block a turn must be **opt-in**. `test-gate.sh` is registered for every project but
exits immediately unless that project has an executable `scripts/test.sh` or sets `KIT_TEST_COMMAND`. A blocking gate inherited by a project
that never asked for it gets the whole plugin disabled.

Leave model choice and tool permissions with the host and project.

Fail open, always. `set -uo pipefail`, and any unexpected condition exits 0 — a bug in a hook must
never be able to wedge a session. Exit 2 is the only code fed back to the model; use it sparingly,
and only where a blocked turn is genuinely warranted.

Verify each hook survives garbage:

```bash
echo 'not json' | ./hooks/<name>.sh; echo "exit=$?"   # must be 0
```

## Versioning

Each plugin has its own `version`, in its own `.claude-plugin/plugin.json` only — the root one for
`vvkit`, `plugins/<stack>/.claude-plugin/plugin.json` for a stack. Set in both the manifest and the
marketplace entry, Claude Code silently prefers the manifest — the marketplace value is never read, so a bump
there looks applied and is not.

**Bump a plugin's version in the same commit as any content change to that plugin.** The install is cached at
`~/.claude/plugins/cache/<marketplace>/<plugin>/<version>/`, so an unbumped push never reaches an
installed plugin: `claude plugin marketplace update` reports success and the inventory is unchanged.
Verified — a new skill was absent from `claude plugin details` until the version moved.

## Commits

`vvkit:committing-changes` — subject shape, body contents, PR title and description. Not restated
here; a rule in two places is a rule that drifts.

## Engineering workflow modernization

Use [the engineering plan](ENGINEERING.md) for scope and acceptance criteria.
Earlier experiments and task lists are historical, not instructions to resume.
