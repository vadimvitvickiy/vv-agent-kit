# vvkit

**An agent-agnostic engineering framework for working on existing software.**

vvkit guides coding agents through the decisions behind a change: what the
product promises, where the behavior belongs, and how to verify the result.
It works with an existing architecture, test suite and build process.

**[Quick start](#quick-start)** · [Agent entry](START.md) · [Project adoption](docs/project-adoption.md) · [Engineering workflow](framework/workflows/change.md)

## Why vvkit?

A save can succeed while an open inbox never shows the new message. Tests of
the writer and reader can both pass if the reader starts with a populated
store. Neither test checks whether an existing subscriber sees the update.

If you ask an agent to **fix the missing message**, vvkit directs it to:

1. **Understand the contract.** Should the inbox update immediately or only
   after a refresh? Look for an approved requirement before inferring one
   from the current implementation.
2. **Trace the handoff.** Follow the write through notification and rendering.
   Identify the first divergence and fix it where the project assigns ownership.
3. **Verify the outcome.** If live delivery is required, open the inbox first,
   send a message, then check that the right message appears exactly once
   without reopening. Report whether the observation reached the screen or
   stopped at an internal boundary.

The same approach applies to a service, SDK or command-line tool. A passing
check supports only the behavior it actually observed.

## How it works

- **Shared methodology.** [Workflows and disciplines](framework/methodology.md)
  guide investigation, design, implementation, testing and independent review.
  A local correction can stay local; not every request needs a plan or a team.
- **Project knowledge.** Approved architecture, feature requirements, exceptions
  and procedures stay in the project's own documents. Keep them current as the
  code changes so the next session can find the reasoning behind a decision.
- **Evidence.** Connect the [behavioral contract](framework/disciplines/knowledge.md#behavioral-contract)
  to checks that distinguish a correct implementation from a plausible mistake.
  [Separate supported claims from gaps](framework/disciplines/verification.md#qualify-the-evidence).

Once vvkit is active, ask ordinary questions. “Why does this update sometimes
arrive twice?” calls for [diagnosis](framework/disciplines/diagnosis.md), not
a patch. “Review this branch” calls for [read-only review](framework/disciplines/review.md),
not permission to merge.

vvkit supplies guidance and optional tools. It does not run its own agent,
replace CI, enforce every instruction or impose an application architecture.

**Upgrading from vv-agent-kit?** This is a breaking change. Read the
[capability comparison and migration checklist](docs/migration.md) before
removing old plugins, especially if you rely on database or test hooks.

## Quick start

**Choose one way to use vvkit.** Personal installation makes the kit available
across projects. Project onboarding is a separate, optional conversation about
the product's rules. Neither requires installing new tools in your product.

| How you work | Start here |
|---|---|
| Freehand | [Install the user-level instructions](#freehand) and start a fresh session. |
| Codex or Claude Code | Use [native lifecycle hooks](integrations/README.md#native-lifecycle-delivery) for automatic context restoration, **or** the file-based installer below with `codex` or `claude` instead of `freehand`. |
| One task, no installation | Give the agent the trusted path to [START.md](START.md) and ask it to follow that entry for your request. |
| A team sharing project rules | With approval, adapt the [project fallback](integrations/README.md#project-fallback) to a kit location everyone can read. |

### Freehand

These commands use `main`. For a pinned checkout, replace `--branch main`
with `--branch v1.6.1`.
With Git and Python 3.9+ on macOS or Linux, start in a tools directory outside
your product. If you already have this checkout, skip the first two commands.

```sh
git clone --branch main https://github.com/vadimvitvickiy/vv-agent-kit.git vvkit
cd vvkit
./vvkit install freehand           # preview the destination and instructions
./vvkit install freehand --apply   # write only after reviewing the preview
./vvkit status freehand
```

This adds a managed section to Freehand's user `AGENTS.md`, a versioned kit
snapshot and a `/vvkit` recovery skill. Existing instructions are preserved.
It does **not** change your product, install Freehand or put `vvkit` on `PATH`.

**Start a fresh Freehand session in your product.** Ask an ordinary question,
such as “How does the app load the first screen? Read only.” You should not
need to mention vvkit. To check a fresh session, look for reads of the installed
`framework/methodology.md` and the relevant procedure (for this example,
`framework/disciplines/exploration.md`) before the explanation.

`./vvkit status freehand` checks configuration, not a running model. “Live
activation unverified” means the command has not observed a session. If a long
session loses the guidance after compaction, use `/vvkit` or start fresh.
Freehand does not automatically reinsert the instructions on every prompt.
For any client, `./vvkit recover` prints a [recovery prompt](integrations/README.md#recover-a-session)
to paste into the affected session without launching another agent.

To update or remove the managed instructions, preview `./vvkit update freehand`
or `./vvkit uninstall freehand` from the kit checkout, then repeat with
`--apply`. See [installation and recovery](integrations/README.md#portable-installation)
for custom homes, backups, conflicts and retained snapshots.

For all clients, `./vvkit status` compares local installation evidence with
this checkout. [Preview native and portable updates](integrations/README.md#local-inventory-and-upgrades)
before making changes. Native staging alone does not switch the plugin.

## Adopting an existing project

You can work on a single task without onboarding. For standing project
knowledge, start with the actual product revision and existing rules. The
[project entry](templates/AGENTS.md) and [architecture outline](templates/context/architecture.md)
are examples for filling verified gaps, not files to install wholesale.

### Initialize a project

In a session with vvkit active, **send `vvkit init` in chat**. The
[first assessment](framework/workflows/adopt.md#vvkit-init) is read-only.
Review the proposed architecture, rules and documentation, decide what to
adopt, and authorize only the changes you want. Setup does not replace
existing guidance or install stack tools automatically. Establish the system's
architecture up front; add feature notes as substantive work reaches each
feature rather than documenting the whole backlog.

### Keep an existing project current

Send **`vvkit reconcile`** in chat to [audit existing guidance](framework/workflows/adopt.md#vvkit-reconcile)
without repeating setup. Review the evidence before approving repairs.
Ordinary development already includes [maintaining affected rules and documents](framework/disciplines/project-guidance.md#maintain-the-contract-with-the-change).

Both requests also work through the [terminal launcher](integrations/README.md#terminal-launcher)
from the product directory when the launcher is on `PATH` and a compatible
client is configured. They are not required before every task.

## Testing a change

[Choose the scope](framework/disciplines/testing.md#select-the-applicable-checks)
that exposes the defect. For a live update, compose the writer and the already
observing reader; separate tests of each might miss a broken handoff. Check
[competing work](framework/disciplines/concurrency-testing.md) at any scope.

[Module and story checks](framework/references/testing-flows.md) exercise
real collaborators across actions and lifetimes. Use the running product
when a claim depends on actual UI, restart or deployment behavior.

## Working alone or with other engineers

Keep one owner for the outcome. Work inline by default. When permitted,
[hand off a bounded question](framework/disciplines/delegation.md#choose-one-bounded-question)
for independent judgment or to isolate a broad investigation. Check returned
evidence before relying on it. No agent runtime is required; self-review does
not replace required independent review.

### Assign one question

Choose **one** [role brief](framework/disciplines/delegation.md#choose-one-bounded-question).
For example, give a separate authorized reader the kit location and this task:

> Use the requirements investigator brief. On the specified revision, which
> behavior after a lost reply is approved, and which is inferred? Read only
> the project rules, relevant decisions, callers and checks. No execution or
> delegation. Return sources, uncertainty and the smallest owner decision in
> at most 200 words.

Replace the question, revision and permissions for the actual task. The briefs
are ordinary Markdown, not registered commands or automatic agent launches.

## Supported stacks

| Stack | What the kit provides |
|---|---|
| [Swift and Xcode](stacks/swift/README.md) | Testing, concurrency and review guidance, test support, build and test runners, lint and navigation tools. |
| [Go](stacks/go/onboarding/README.md) | Build, vet, tests, lint and formatting procedures and scripts. |
| [Backend](stacks/backend/onboarding/README.md) | Local PostgreSQL, Compose and migration checks. |

Use the project's existing tools first. The methodology works without a
stack pack. An [optional Swift testing skill](integrations/README.md#optional-swift-test-discovery)
helps Codex and Claude Code find the same guidance available in Markdown.

## Where guidance lives

| Scope | Authority |
|---|---|
| Shared engineering responsibilities | [Methodology](framework/methodology.md) and its linked disciplines |
| Platform practices and optional scripts | [Stack guidance and optional onboarding](stacks/README.md) |
| Binding architecture, permissions and procedures | The project's own rulebook and linked documents |
| Activation and optional client adapters | [Integrations](integrations/README.md) deliver guidance; they do not own project policy. |

[Engineering principles](ENGINEERING.md) · [Framework design](docs/methodology-first.md) · [Migration](docs/migration.md) · [Contributing](CONTRIBUTING.md) · [MIT license](LICENSE)
