# vv-agent-kit

[![validate](https://github.com/vadimvitvickiy/vv-agent-kit/actions/workflows/validate.yml/badge.svg)](https://github.com/vadimvitvickiy/vv-agent-kit/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

vvkit combines reusable development skills with [resumable development tasks](runtime/README.md#resume-a-development-task) and portable reviews.
Claude Code and Codex have native plugin packages. Other hosts can use the
same local review process through JSON and a command line.

Choose [Solo, Collaborative or Orchestrated](runtime/README.md#choose-an-execution-mode)
independently of guidance level. For one model working through a difficult
problem, use `task-start --mode solo` or request Solo mode in the active host.

## Start without a plugin

From this checkout with Python 3.9+, use `python3 -m runtime.vvkit guide` to
list the portable workflows. Read one with `python3 -m runtime.vvkit guide
planning-changes`. Each guide lists its optional references.

For projects with [versioned acceptance rules](runtime/README.md#require-named-tests-for-versioned-rules),
use [`rule-impact`](runtime/README.md#find-linked-rules-from-a-diff) to find
candidate checks for a diff and `rule-history` to recover earlier attempts.

With Git, start a review of staged changes
and use the returned run ID in place of RUN.

```sh
python3 -m runtime.vvkit local-start --repo /path/to/project --staged
python3 -m runtime.vvkit local-brief RUN
python3 -m runtime.vvkit local-lines RUN --file 0
```

For hosts without a checkout, [build a single Python archive](runtime/README.md#run-outside-the-checkout).
Any authorized local coordinator can continue with the same state database
and run ID. The host chooses how to perform each role. The [runtime guide](runtime/README.md)
explains structured guidance, report submission and independent checks.
Local Git review keeps the diff on the host. The [Parcel trial](examples/parcel/README.md)
also supports a bounded edit in a disposable clone. With authorization, DeepSeek
receives a fixed problem description and proposes an expression. The host applies
the edit and runs the checks locally.

## What vvkit verifies

Start with the behavior a reviewer should be able to observe. For example,
Parcel charges for each started weight block. A test at the exact boundary
can pass even if the next gram is free. Check both cases before accepting
the rounding rule.

```mermaid
flowchart LR
    P[Assess and plan] --> E[Edit] --> R[Review Git snapshot]
    R -->|Approved| T[Run checks]
    R -->|Changes requested| E
    T -->|Failed or missing evidence| W[Rework] --> R
    T -->|Evidence matches| V[Verified for this snapshot]
```

The host drives this [task loop](runtime/README.md#resume-a-development-task).
A role describes a responsibility. The host chooses who performs it and which
tools they may use. [Solo](runtime/README.md#solo-walkthrough) uses one model
and self-review. Collaborative mode allows selected handoffs. Orchestrated mode
requires a dependency schedule. A scheduled reviewer can still share the
author's assumptions. If independent review is required, obtain it separately.

### How this differs from GRACE

The point of comparison is Ivanov's [public GRACE 7 description](https://vk.ru/@turboplanner-grace-7).
The table shows where vvkit puts each responsibility. Community projects such as
[Vector Grace](https://github.com/Osmosy/vector-grace) interpret GRACE separately.
[CHORUS](https://github.com/ai-forever/CHORUS) addresses model coordination.
Neither establishes how Ivanov's private implementation behaves.

| GRACE concern | What vvkit checks and what the project owns |
|-|-|
| Requirements and expected evidence | Projects can link [versioned rules](runtime/README.md#require-named-tests-for-versioned-rules) to named tests. Missing passing IDs leave the result unverified. Reviewers check the assertions. |
| Module contracts | [Architecture assessment](runtime/README.md#assess-architecture-and-observability) records boundaries and risks. Projects enforce interfaces through their own tests and tooling. |
| Runtime logs | A [task trace](runtime/README.md#trace-a-development-task) records workflow events. Application behavior needs separate instrumentation. |
| Semantic review | The host evaluates findings against intent and records a decision. A well-formed report alone cannot establish correctness. |
| Drift | Resume checks the saved snapshot and bound criteria. [Path matches](runtime/README.md#find-linked-rules-from-a-diff) suggest rules to inspect. Unlinked behavior changes can escape detection. |

### Moving from the pre-framework workflow

The [earlier skills](https://github.com/vadimvitvickiy/vv-agent-kit/tree/1facbff/skills)
already supported delegation. The runtime adds resumable evidence and
[review history](runtime/README.md#rework-a-rejected-change). Two defaults matter
when upgrading.

- The earlier review skill requested review after substantial work and before
  every default-branch merge. The current skill leaves that choice to the host
  and project. Put mandatory review requirements in project instructions and
  enforce them in the merge process.
- The opt-in test reminder now requires a passing receipt. A fresh build log,
  failed run, empty run or run started before the edit used to silence it.
  Older runners that write only logs trigger reminders even after successful
  tests. See the [receipt format](#what-you-get). The updated Swift template
  also rejects a result bundle in which every test was skipped.

There is no matched vvkit benchmark showing a general advantage for multiple
agents. To evaluate delegation, repeat the same tasks in Solo and with separate
workers. Run the earlier workflow with the same worker counts to isolate the
framework's effect. Hold starting revisions, model, tools and total budget
fixed. Compare independent checks, regressions, rework, elapsed time and total
tokens across all workers, grouped by task type.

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
them. `/vvkit:onboard` installs every stack it detects.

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

Skills load on their own when the situation matches. You never have to name one.

**Neutral — apply in any repository, in any language:**

| Skill | Fires when |
|-|-|
| [`applying-architecture-principles`](skills/applying-architecture-principles/SKILL.md) | A change raises a trade-off about module ownership, abstraction or refactoring |
| `designing-changes` | A change is asked for and the approach is not agreed yet, or the request is open-ended |
| `planning-changes` | An agreed design needs a plan, or a written plan is being carried out or resumed |
| `writing-tests` | Behavior changes, a bug is fixed, or a test needs judging on whether it earns its place |
| `pruning-tests` | A test suite is audited for low-value tests, or tests are deleted, merged or rewritten |
| `verifying-changes` | Deciding what to build or run, and before claiming anything is done or passing |
| `reflecting-on-changes` | Code was just written or changed — self-review of owned changes, including commits and new files |
| `debugging-systematically` | A test fails or behavior does not match expectation — before any fix is proposed |
| `reviewing-code` | Reading a diff for defects, asking for a review, or receiving one on your own change |
| `orchestrating-work` | Selecting or resuming an execution mode and assigning roles |
| `delegating-work` | Preparing an authorized handoff or checking returned work |
| `choosing-subagent-models` | Apply the native host model policy for an authorized launch |
| `exploring-a-codebase` | Starting in an unfamiliar repo, or a map or architecture note looks stale |
| `writing-comments` | A diff adds explanatory prose alongside code |
| `writing-logs` | Adding log statements, or deciding what level a message belongs at |
| `committing-changes` | Writing a commit message, describing a pull request, or integrating a finished branch |
| `resolving-conflicts` | A merge, rebase or cherry-pick conflicts, or a branch is integrated across a refactor the other side made |
| `capturing-decisions` | A rationale emerges that would otherwise die with the session |
| `injecting-dependencies` | Writing a constructor, or adding a parameter so something can be swapped in a test |
| `writing-project-instructions` | A `CLAUDE.md` is being edited, has grown long, or repeats an installed skill |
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
| `/vvkit:onboard` | Scaffolds the `.claude/` and `.agents/` layout into a project, verifying every convention it writes against the actual code first |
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
| `using-vvkit` | Injects which skill to load in which situation, at session start and after `/clear` or compaction |
| `subagent-model-gate` | Asks for a model on ordinary Claude launches when no selection is visible. Defers to configured models, forks and plugin agents. On by default; `KIT_SUBAGENT_MODEL_GATE=0` turns it off |
| `test-gate` | Opt-in reminder once per session unless a nonempty passing run started after the latest source change |
| `swiftlint` (`vvkit-swift`) | Autocorrects an edited Swift file; surfaces only what it could not fix |
| `gofmt` (`vvkit-go`) | Formats an edited Go file with goimports, or gofmt when goimports is absent |
| `db-guard` (`vvkit-backend`) | Refuses schema-dropping tool commands (`drizzle-kit push --force`, `prisma migrate reset`, `rails db:reset`, `migrate drop`) and DROP/TRUNCATE/unbounded DELETE or UPDATE sent to a non-local database, until re-run with `KIT_DB_ACK=1`. A tripwire, not a security boundary; `KIT_DB_GUARD=0` turns it off |
| `squawk` (`vvkit-backend`) | Lints an edited up-migration with [squawk](https://squawkhq.com) when it is installed: non-concurrent indexes, table rewrites, constraints without `NOT VALID`, missing `lock_timeout` |

The Stop reminder reads `vvkit-result.json` in the configured test log directory.
Updated Go and Swift templates reset the file to `{}` at launch and publish a
successful result using the run start time in Unix seconds. For example,
`{"started":1785542400,"passed":12,"failed":0,"exit":0}`. Existing projects own
their generated scripts. Update the runner to emit this record or expect a reminder
on changed code. A recent raw log alone cannot silence it. The verifier must still
confirm that the intended cases ran.

## The one rule

Everything in this repo answers a single question:

> **Does this text stay true in another repo?**

| Answer | Home | Consequence |
|-|-|-|
| Yes | `skills/`, `agents/`, `commands/`, `hooks/` | Lives in the plugin. Never copied into a project. Updating the plugin updates every project at once. |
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
| `applying-architecture-principles`, `designing-changes`, `planning-changes`, `orchestrating-work`, `delegating-work`, `choosing-subagent-models`, `exploring-a-codebase`, `capturing-decisions`, `debugging-systematically`, `injecting-dependencies`, `reflecting-on-changes`, `resolving-conflicts`, `committing-changes`, `writing-project-instructions`, `writing-skills` | — |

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
skills/            the neutral tier — the vvkit plugin
commands/          /vvkit:onboard, /vvkit:review, /vvkit:scripts, /vvkit:explore, /vvkit:wire,
                   /vvkit:worktree, /vvkit:merge, /vvkit:rebase, /vvkit:open-pr
agents/            architecture-surveyor, commit-reviewer, test-runner
hooks/             session context, skill routing, subagent model gate, test gate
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
scripts/test.sh           run tests; writes the result the Stop hook reads
scripts/lint.sh           lint; fails on errors only
scripts/map.sh            regenerate the ranked code map
scripts/setup-tooling.sh  bind xcodebuildmcp and sourcekit-lsp to Xcode's cache
```

They auto-detect project, scheme and simulator at runtime — nothing is substituted in, so a renamed
scheme does not break them. Every performance choice in them was measured on a large Xcode project;
the table in `commands/scripts.md` records what and why.

An executable `scripts/test.sh` opts into the Stop reminder. For custom runners,
see the result format under Hooks.

`setup-tooling.sh` exists because two tools pick a build location for you and neither says so. The
`xcodebuildmcp` CLI builds into a private store — 3.53 GB of duplicate cache measured on one
checkout, cold on every build — and `sourcekit-lsp` with no build config falls back to a macOS
target and reports `No such module 'UIKit'` on every file in an iOS framework. Both configs name a
path hashed from the checkout's location, so they are generated per clone and never committed.

## Developing

```bash
./scripts/validate.sh                  # exit 0 required
./scripts/validate.sh tests/fixtures   # must exit 1 with ten violations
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
