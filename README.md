# vv-agent-kit

[![validate](https://github.com/vadimvitvickiy/vv-agent-kit/actions/workflows/validate.yml/badge.svg)](https://github.com/vadimvitvickiy/vv-agent-kit/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

A portable engineering workflow for changing existing products. The shared
instructions work from a trusted checkout, with no plugin, agent settings,
model selection, subagents or hooks required. Claude Code and Codex packages
are optional adapters. Projects own their requirements, tooling and permissions.

## Engineering workflow

**No installation:** point a reader at [START.md](START.md) in this checkout.
No automatic discovery is assumed.

For an existing repository, use [project adoption](framework/workflows/adopt.md)
(`/vvkit:onboard` or `$vvkit-onboard`). Ask to **investigate** for a read-only
proposal, **adopt** to fill approved gaps, or **reconcile** to correct guidance
that has drifted. See [adoption decisions and examples](docs/project-adoption.md).

[The methodology](framework/methodology.md) defines what to decide, which
constraints travel with the work and where to stop. [The change workflow](framework/workflows/change.md)
connects features, bugs, refactors, performance and resume to the relevant
[engineering disciplines](framework/disciplines/). Read only what the decision needs.

For native discovery, `vvkit:developing-changes` in Claude and
`$vvkit-developing-changes` in Codex deliver the same method. Skill names
and triggers are packaging, not an execution order. No runtime is required.
See [how the adapters are built](docs/methodology-first.md).

## Install in Codex

```bash
codex plugin marketplace add vadimvitvickiy/vv-agent-kit
codex plugin add vvkit@vv-agent-kit-codex
codex plugin list --marketplace vv-agent-kit-codex --json
```

Start a new Codex session. These are native plugins, managed by Codex rather than
copied into user skills. Invoke workflows such as `$vvkit-review` and
`$vvkit-debugging-systematically`. The Swift pack is a separate plugin; see
[codex/README.md](codex/README.md) for project scoping, updates and adaptation limits.

## Install in Claude Code

```bash
claude plugin marketplace add vadimvitvickiy/vv-agent-kit
claude plugin install vvkit@vv-agent-kit
```

Then confirm what Claude Code actually discovered — not what the layout suggests:

```bash
claude plugin details vvkit
```

The neutral disciplines are namespaced `vvkit` — `/vvkit:onboard`, `vvkit:writing-tests`. Each stack
is its own plugin, namespaced after it — `vvkit-swift:swift-testing`, `vvkit-swift:swift-reviewer`.

### Adding a stack to a project

`vvkit` is installed once, for your user, and applies everywhere. A stack is installed per project,
in the repos that use it:

```bash
claude plugin install vvkit-swift@vv-agent-kit --scope project
claude plugin details vvkit-swift
```

That records `vvkit-swift` — and `vvkit`, its dependency — as `true` under `enabledPlugins` in the
project's `.claude/settings.json`, which is committed, so teammates get the same stack. A repo without it —
a backend service — never sees the Swift skills, agents or hooks, and pays no listing space for
them. `/vvkit:onboard` offers matching stacks; install only the ones you select.

### Companion plugins

Where someone else maintains the better skill for a stack, the kit points at it instead of copying
it — a copy is a fork, and a fork drifts. Each pack lists its companions in `pack.json`, and
`/vvkit:onboard` offers them per project:

| Stack | Companion | Covers |
|-|-|-|
| Swift | `swift-concurrency@swift-concurrency-agent-skill` ([AvdLee](https://github.com/AvdLee/Swift-Concurrency-Agent-Skill)) | Swift 6 strict-concurrency migration and current concurrency APIs |
| Swift | `swiftui-pro@swiftui-agent-skill` ([twostraws](https://github.com/twostraws/swiftui-agent-skill)) | Current SwiftUI APIs over deprecated ones, VoiceOver |
| Backend | `postgres-best-practices@supabase-agent-skills` ([Supabase](https://github.com/supabase/agent-skills)) | Postgres query, schema, locking and connection rules |
| Backend | `supply-chain-risk-auditor@trailofbits`, `insecure-defaults@trailofbits` ([Trail of Bits](https://github.com/trailofbits/skills)) | Dependency supply-chain risk; hardcoded secrets and weak defaults |

Each is installed like a stack, with its marketplace declared at project scope so teammates get it:

```bash
claude plugin marketplace add AvdLee/Swift-Concurrency-Agent-Skill --scope project
claude plugin install swift-concurrency@swift-concurrency-agent-skill --scope project
```

### Optional tools

A pack's `tools` are command-line tools its skills know how to use but no build needs. Onboarding
offers them, adding the ones picked to the project's `Brewfile`:

| Stack | Tool | Covers |
|-|-|-|
| Swift | [`simslim`](https://github.com/mobai-app/simslim) | Disables a simulator's background daemons to cut its memory. `xcode-builds` checks it before a missing push or a stale widget gets debugged as an app bug |

## What you get

Native hosts may discover skills automatically. Direct Markdown use needs no host discovery.

**Neutral — apply in any repository, in any language:**

| Skill | Fires when |
|-|-|
| `adopting-projects` | Investigating project practices, establishing guidance or reconciling drift |
| `developing-changes` | Starting or resuming implementation of a feature, fix, refactor or performance change |
| `designing-changes` | A change is asked for and the approach is not agreed yet, or the request is open-ended |
| `planning-changes` | An agreed design needs a plan, or a written plan is being carried out or resumed |
| `writing-tests` | Behavior changes, a bug is fixed, or a test needs judging on whether it earns its place |
| `pruning-tests` | A test suite is audited for low-value tests, or tests are deleted, merged or rewritten |
| `verifying-changes` | Checking behavior, performance or recovery and before claiming success |
| `reflecting-on-changes` | Self-review of the actual task changes, including staged and new files |
| `debugging-systematically` | A test fails or behavior does not match expectation — before any fix is proposed |
| `reviewing-code` | Reading a diff for defects, asking for a review, or receiving one on your own change |
| `delegating-work` | An authorized handoff is being considered, prepared or checked |
| `exploring-a-codebase` | Starting in an unfamiliar repo, or a map or architecture note looks stale |
| `writing-comments` | A diff adds explanatory prose alongside code |
| `writing-logs` | Planning and checking runtime diagnostics, logs, traces or metrics |
| `committing-changes` | Writing a commit message, describing a pull request, or integrating a finished branch |
| `resolving-conflicts` | A merge, rebase or cherry-pick conflicts, or a branch is integrated across a refactor the other side made |
| `capturing-decisions` | Feature rules, edge cases or decision rationale need preserving |
| `injecting-dependencies` | Writing a constructor, or adding a parameter so something can be swapped in a test |
| `writing-project-instructions` | Project rules or links to local skills and documents in `AGENTS.md` need attention |
| `writing-skills` | Authoring or editing a component of this plugin |

**Go (`vvkit-go`) and Backend (`vvkit-backend`) — tooling, no skills.** They ship scripts,
configuration and hooks:

| Plugin | Ships |
|-|-|
| `vvkit-go` | `scripts/{build,test,lint}.sh` — `test.sh` runs `-race -count=1 -shuffle=on` and fails when 0 tests ran, which `go test` reports as a pass. A golangci-lint v2 config drawn from maratori's golden config, Prometheus, Consul and cluster-api. Format-on-edit with goimports or gofmt |
| `vvkit-backend` | A database guard hook. squawk lint on every edited migration. `compose.yaml` for Postgres 18 and optional Redis. `scripts/db.sh`, whose `reset` refuses a non-local target |

**Swift (`vvkit-swift`) — the same disciplines, instantiated:**

| Skill | Fires when |
|-|-|
| `swift-testing` | Writing tests with Swift Testing, including for concurrent or shared state |
| `swift-testing-async` | Testing async/await code, or a test that sleeps or polls for work in flight |
| `swift-concurrency` | Swift code shares state across threads, queues or isolation domains |
| `swift-style` | Creating or editing a Swift type — member order, layout, `guard` vs `if` |
| `swift-logging` | Adding logging through `os.Logger` or an equivalent facade |
| `xcode-builds` | Building, compile-checking, testing or driving a simulator |

**Commands and agents:**

| Component | Does |
|-|-|
| `/vvkit:onboard` | Merges missing guidance; preserves host instructions and offers layout and tools separately |
| `/vvkit:review` | Resolves the diff, routes it to the reviewer for the detected language, reports by severity |
| `/vvkit:scripts` | Writes `build.sh`, `test.sh`, `lint.sh` and `map.sh` into a project and verifies them by running them |
| `/vvkit:explore` | Regenerates the code map and reconciles it against the hand-written architecture notes |
| `/vvkit:wire` | Reconciles a `CLAUDE.md` against the installed skills, replacing duplicated rules with references |
| `/vvkit:worktree` | Hands each independent task to an agent in its own git worktree and branch, using the harness's worktree isolation. Only runs when typed |
| `/vvkit:merge` | Commits staged work, merges the base into the branch, verifies, merges the branch into the base and removes the branch and its worktree — plain git; `--rebase` for linear history. Only runs when typed |
| `/vvkit:rebase` | Rebases the current branch onto a local or remote base and adapts it to refactors the base made. Only runs when typed |
| `/vvkit:open-pr` | Writes a pull request title and description, pushes the branch and opens the creation page in the browser without submitting. Only runs when typed |
| `vvkit:commit-reviewer` | Read-only review subagent for commits that already exist — the range as a whole, then each commit |
| `vvkit:architecture-surveyor` | Read-only survey around a planned change — sibling features, who owns each type crossing a boundary, how each abstraction was extended before — with counts and `file:line` |
| `vvkit:test-runner` | Runs a known test, build or lint command and returns the exit code, counts and failures verbatim, keeping the output out of the main conversation |
| `vvkit-swift:swift-reviewer` | Read-only Swift review subagent — correctness first, conventions second |

**Hooks**, all fail-open and none of them opinionated about your project unless you ask:

| Hook | Event |
|-|-|
| `session-context` | Injects branch and working-tree state at session start |
| `using-vvkit` | Injects which skill to load in which situation, at session start, resume and after `/clear` or compaction |
| `test-gate` | One reminder per session for changes without a newer passing-run marker — **inert unless the project opts in** |
| `swiftlint` (`vvkit-swift`) | Autocorrects an edited Swift file; surfaces only what it could not fix |
| `gofmt` (`vvkit-go`) | Formats an edited Go file with goimports, or gofmt when goimports is absent |
| `db-guard` (`vvkit-backend`) | Refuses schema-dropping tool commands (`drizzle-kit push --force`, `prisma migrate reset`, `rails db:reset`, `migrate drop`) and DROP/TRUNCATE/unbounded DELETE or UPDATE sent to a non-local database, until re-run with `KIT_DB_ACK=1`. A tripwire, not a security boundary; `KIT_DB_GUARD=0` turns it off |
| `squawk` (`vvkit-backend`) | Lints an edited up-migration with [squawk](https://squawkhq.com) when it is installed: non-concurrent indexes, table rewrites, constraints without `NOT VALID`, missing `lock_timeout` |

## The one rule

Everything in this repo answers a single question:

> **Does this text stay true in another repo?**

| Answer | Home | Consequence |
|-|-|-|
| Yes | `framework/` for engineering guidance; host adapters for operations | Ships through the plugin. Never copied into a project. Updating the plugin updates every project at once. |
| No | `templates/`, `plugins/<stack>/templates/` and `rules/` | Inert data. `/vvkit:onboard` scaffolds it into a project, which then owns it. |

A target name, a script path, a scheme, a ticket prefix inside a skill is the defect this plugin
exists to prevent. `scripts/validate.sh` enforces the mechanical half of that rule; the judgment
half is why `vvkit:writing-skills` exists.

## Two tiers, one plugin per stack

The neutral tier is the `vvkit` plugin. Each stack is a plugin of its own, installed only in the
projects that use it. The tier is expressed by the name, and by what each skill
refuses to repeat.

| Neutral — the discipline | Swift — the instantiation |
|-|-|
| `writing-tests`, `pruning-tests` | `swift-testing`, `swift-testing-async` |
| `writing-logs` | `swift-logging` |
| `writing-comments` | `swift-style` |
| `verifying-changes` | `xcode-builds` |
| `reviewing-code` | `swift-reviewer` (agent) |
| `adopting-projects`, `developing-changes`, `designing-changes`, `planning-changes`, `delegating-work`, `exploring-a-codebase`, `capturing-decisions`, `debugging-systematically`, `injecting-dependencies`, `reflecting-on-changes`, `resolving-conflicts`, `committing-changes`, `writing-project-instructions`, `writing-skills` | — |

Each Swift skill declares its neutral counterpart as `REQUIRED BACKGROUND` and does **not** restate
it. Restating is how one ruleset ends up in three files that then drift apart — the validator checks
that the cross-references resolve, but only discipline keeps them from being copies.

Adding a stack means adding a `plugins/<stack>/` plugin — its own manifest declaring `vvkit` as a
dependency, the skills that pair with the neutral tier, and its `pack.json` — plus a marketplace
entry. Nothing about the neutral tier changes.

A stack skill is only worth adding where a model gets the stack wrong without it.
`vvkit-go` and `vvkit-backend` ship tooling instead: scripts, configuration and hooks.

## Layout

```
framework/         canonical methodology, workflow, disciplines and references
adapters/          host discovery metadata, not engineering policy
skills/            generated native entries plus host authoring guidance
commands/          /vvkit:onboard, /vvkit:review, /vvkit:scripts, /vvkit:explore, /vvkit:wire,
                   /vvkit:worktree, /vvkit:merge, /vvkit:rebase, /vvkit:open-pr
agents/            architecture-surveyor, commit-reviewer, test-runner
hooks/             session context, skill routing, test gate
templates/         the neutral project scaffold
plugins/swift/     the vvkit-swift plugin: skills, reviewer agent, lint hook, and the pack
                   (pack.json, rules/, templates/) that onboard copies into a project
plugins/go/        the vvkit-go plugin: format hook, and scripts and golangci config to copy
plugins/backend/   the vvkit-backend plugin: database guard and squawk hooks, compose and db.sh
scripts/      validate.sh — the structural gate
tests/        fixtures the validator must reject
```

Discovery is by convention, not declared in the manifest. Only `skills/`, `agents/` and `commands/`
at a plugin's root are picked up, so a skill nested any deeper **silently never loads** — which is
also why `plugins/swift/skills/` is invisible to `vvkit` and belongs to `vvkit-swift` alone.

Hooks are the exception: `hooks/*.sh` alone is inert. They must be declared in `hooks/hooks.json`,
and `${CLAUDE_PLUGIN_ROOT}` resolves only inside that manifest.

## Generated project scripts

`/vvkit:scripts` writes a stable interface into a target project:

```
scripts/build.sh          compile-check
scripts/test.sh           run tests; publish a marker after a nonempty passing run
scripts/lint.sh           lint; fails on errors only
scripts/map.sh            regenerate the ranked code map
scripts/setup-tooling.sh  bind xcodebuildmcp and sourcekit-lsp to Xcode's cache
```

They auto-detect project, scheme and simulator at runtime — nothing is substituted in, so a renamed
scheme does not break them. Every performance choice in them was measured on a large Xcode project;
the table in `commands/scripts.md` records what and why.

An executable `scripts/test.sh` or explicit `KIT_TEST_COMMAND` enables the
Stop reminder. Existing projects: merge the [marker changes](commands/scripts.md#5-wire-the-reminder)
into your runner. Plain logs no longer suppress reminders. The marker is a
local hint only, not evidence that the right cases ran. Concurrent runs,
timestamp ties and untracked environments can make this hint unreliable.

`setup-tooling.sh` exists because two tools pick a build location for you and neither says so. The
`xcodebuildmcp` CLI builds into a private store — 3.53 GB of duplicate cache measured on one
checkout, cold on every build — and `sourcekit-lsp` with no build config falls back to a macOS
target and reports `No such module 'UIKit'` on every file in an iOS framework. Both configs name a
path hashed from the checkout's location, so they are generated per clone and never committed.

## Developing

```bash
./scripts/validate.sh                  # exit 0 required
./scripts/validate.sh tests/fixtures   # must exit 1 with nine violations
claude plugin validate .               # exit 0 required
```

The second command is the one that matters. A validator that passes everything is worse than none,
so the fixtures exist to prove it still rejects a mismatched `name`, a workflow-narrating
`description`, a dead cross-reference, a leaked placeholder, a missing H1 and an `@`-link.

Installing copies the repo into `~/.claude/plugins/cache/vv-agent-kit/vvkit/<version>/`, so **edits
to a working tree are not live**. After a change:

```bash
claude plugin marketplace update vv-agent-kit
claude plugin details vvkit
```

See [CONTRIBUTING.md](CONTRIBUTING.md), and `vvkit:writing-skills` for the authoring contract.

## License

MIT — see [LICENSE](LICENSE).
