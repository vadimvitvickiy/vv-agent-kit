# Working on vv-agent-kit

The root `vvkit` plugin contains shared skills. Stack-specific plugins live in
`plugins/<stack>/`. The portable development runtime lives in `runtime/`.

## Development loop

Complete this loop after every change.

1. When shipped plugin content changes, bump the version in that plugin's source
   manifest in the same commit. Keep the version out of marketplace entries.
   Regenerate affected packages with `python3 scripts/build-codex.py`.
2. Run `./scripts/validate.sh` and the relevant tests before every commit.
   Require exit 0. Check generated packages with `python3 scripts/build-codex.py --check`
   when their sources change. For runtime changes, run
   `python3 -m unittest discover -s tests/runtime`.
3. If you changed the validator, also run `./scripts/validate.sh tests/fixtures`.
   Expect exit 1 and ten violations.
4. Commit and push. Follow [committing changes](skills/committing-changes/SKILL.md)
   for commit messages and pull requests.
5. Refresh the local marketplace and installed kit plugins for the active host
   if supported. Preserve installation scope and enabled state. Verify installed
   versions against the marketplace revision.

## Shared content

Keep reusable instructions in the plugin's `skills/`, `agents/`, `commands/` and
`hooks/`. Put project-specific values such as target names, script paths, schemes
and ticket prefixes in templates or stack rules.

## Skill authoring

- Match `name` to the directory exactly. Use lowercase letters, digits and hyphens.
- Start `description` with `Use when` and describe only the triggering conditions.
  Summarizing the workflow can lead agents to skip the skill body.
- Name shared skills with verb-first gerunds such as `writing-tests`. Prefix stack
  skills with their stack, as in `swift-testing`.
- Open a stack skill with `**REQUIRED BACKGROUND:** vvkit:<neutral-skill>`.
  Refer to the shared guidance without repeating it.
- Put references of 100 or more lines in `references/` beside `SKILL.md`.
  Link them with plain paths so agents can load them on demand.

## Hooks

Register hooks in `hooks/hooks.json`. Resolve plugin paths in the manifest.
Turn-blocking gates require explicit opt-in. A hook that rejects a single
correctable tool call may default to enabled if it provides an off switch.

Use `set -uo pipefail`. Exit 0 on unexpected conditions and reserve exit 2 for
intentional blocks. Check that each changed hook exits 0 on malformed input.

```sh
printf '%s\n' 'not json' | ./hooks/<name>.sh
```
