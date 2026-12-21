# vvkit

A software engineering methodology for working on existing products. Use it
from a checkout, alongside the project's own instructions. No installation,
configuration or generation step is required.

**[Start here](START.md)** · [Adopt a project](framework/workflows/adopt.md) · [Change a product](framework/workflows/change.md)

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

## Initialize a project

In the project, send **`vvkit init`** in a session with [standing instructions](integrations/README.md).
Or use the [terminal launcher](integrations/README.md#terminal-launcher) from the project directory:

```sh
vvkit init
```

The [first assessment](framework/workflows/adopt.md#vvkit-init) proposes how to
document the project's engineering decisions. Confirm or defer the proposed
rules and choose what to write. Stack tools are optional. No automatic
scaffold, package install or replacement of existing guidance.

## Keep an existing project current

Use **`vvkit reconcile`** in chat or the terminal to [audit existing guidance](framework/workflows/adopt.md#vvkit-reconcile)
without repeating setup. Review the evidence and choose which repairs to apply.
Ordinary development already includes [maintaining affected rules and documents](framework/disciplines/project-guidance.md#maintain-the-contract-with-the-change)
in the same change. A separate cleanup command is not required for that.

## Automatic use

Preview `./vvkit install freehand` (or `codex`, `claude`) before adding
`--apply`. See [portable installation](integrations/README.md#portable-installation)
for updates, recovery and removal. For Codex and Claude, use
[native lifecycle hooks](integrations/README.md#native-lifecycle-delivery)
instead when automatic context restoration is needed. `vvkit init` and `vvkit reconcile` also propose an
[every-request rule](framework/disciplines/project-guidance.md#make-vvkit-standing-guidance)
in the shared project entry. A client reading `AGENTS.md` can follow that rule
without a plugin if it can read the team's trusted kit. Verify both delivery
and actual use; neither skill discovery nor an installed plugin proves either.

## Testing a change

[Choose the scope](framework/disciplines/testing.md#select-the-applicable-checks)
that exposes the defect. For a live update, compose the writer and the already
observing reader; separate tests of each might miss a broken handoff. Check
[competing work](framework/disciplines/concurrency-testing.md) at any scope.

[Swift guidance](stacks/swift/README.md) applies during ordinary development,
not just setup. Native clients can also use an [optional test skill](integrations/README.md#optional-swift-test-discovery).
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
