# vvkit

A software engineering methodology for working on existing products. Use it
alongside the project's own instructions. Follow the Markdown directly or
configure your agent to use it automatically.

**[Quick start](#quick-start)** · [Agent entry](START.md) · [Adopt a project](framework/workflows/adopt.md) · [Change a product](framework/workflows/change.md)

- **Understand the product.** Trace a real operation to its visible result.
  Distinguish current behavior, approved requirements and open decisions.
- **Design the change.** Identify who owns the behavior, what must stay true
  and how to observe the outcome. Refactor first if the boundary cannot support it.
- **Verify the result.** Derive observable expectations from the
  [behavioral contract](framework/disciplines/knowledge.md#behavioral-contract).
  Check actual outcomes and [distinguish supported claims from gaps](framework/disciplines/verification.md#qualify-the-evidence).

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

These commands use the **1.6.0 candidate**, not the earlier release on `main`.
With Git and Python 3.9+ on macOS or Linux, start in a tools directory outside
your product. If you already have this checkout, skip the first two commands.

```sh
git clone --branch feat/behavioral-contracts https://github.com/vadimvitvickiy/vv-agent-kit.git vvkit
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

To update or remove the managed instructions, preview `./vvkit update freehand`
or `./vvkit uninstall freehand` from the kit checkout, then repeat with
`--apply`. See [installation and recovery](integrations/README.md#portable-installation)
for custom homes, backups, conflicts and retained snapshots.

## Initialize a project

In a session with vvkit active, **send `vvkit init` in chat**. The
[first assessment](framework/workflows/adopt.md#vvkit-init) is read-only.
Review the proposed architecture, rules and documentation, decide what to
adopt, and authorize only the changes you want. Setup does not replace
existing guidance or install stack tools automatically.

## Keep an existing project current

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

[Swift guidance](stacks/swift/README.md) applies during ordinary development,
not just setup. Codex and Claude plugins can also include an [optional test skill](integrations/README.md#optional-swift-test-discovery).
The skill only helps find the same instructions.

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

## Where guidance lives

| Scope | Authority |
|---|---|
| Shared engineering responsibilities | [Methodology](framework/methodology.md) and its linked disciplines |
| Platform practices and optional scripts | [Stack guidance and optional onboarding](stacks/README.md) |
| Binding architecture, permissions and procedures | The project's own rulebook and linked documents |

For adoption, start with the actual product revision and existing rules. The
[project entry](templates/AGENTS.md) and [architecture outline](templates/context/architecture.md)
are examples for filling verified gaps, not files to install wholesale.

[Engineering principles](ENGINEERING.md) · [Adoption rationale](docs/project-adoption.md) · [Contributing](CONTRIBUTING.md)
