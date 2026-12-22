# vvkit

**An agent-agnostic engineering framework for working on existing software.**

vvkit guides coding agents through the decisions behind a change: what the
product promises, where the behavior belongs, and how to verify the result.
It works with an existing architecture, test suite and build process.
**Install it for yourself, not your team.** No project setup, shared agent
configuration or repository changes are needed to use it.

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

With Git and Python 3.9+ on macOS or Linux, clone outside the product.
Use `main` for integrated code. The knowledge policy commands and interactive
Freehand launcher below require 1.12.0 or newer (use this branch's checkout
when previewing unreleased changes).

```sh
git clone --branch main https://github.com/vadimvitvickiy/vv-agent-kit.git "$HOME/vvkit"
export PATH="$HOME/vvkit:$PATH"   # this shell only
cd /path/to/your/product
vvkit run                        # print a prompt to paste, no client setup
```

Already have the kit? Put its trusted directory on PATH instead of cloning again.
Choose one delivery path:

| How you work | Start here |
|---|---|
| Freehand | [Install the user-level instructions](#freehand) and start a fresh session. |
| Codex or Claude Code | Use [native lifecycle hooks](integrations/README.md#native-lifecycle-delivery) where supported and trusted, **or** the file-based installer below with `codex` or `claude` instead of `freehand`. |
| One task, no installation | Give the agent the trusted path to [START.md](START.md) and ask it to follow that entry for your request. |
| One session, no settings changes | From the product, use `vvkit run freehand`, `vvkit run codex` or `vvkit run claude` with a trusted launcher on PATH. `vvkit run` prints a prompt for any client, including Freehand. |

### Freehand

For personal activation across projects, using the launcher above:

```sh
vvkit install freehand           # preview the destination and instructions
vvkit install freehand --apply   # write only after reviewing the preview
vvkit status freehand
```

This adds a managed section to Freehand's user `AGENTS.md`, a versioned kit
snapshot, `/vvkit` recovery and `/vvkit-knowledge` skills. Existing instructions are preserved.
It does **not** change your product, install Freehand or put `vvkit` on `PATH`.

**Start a fresh Freehand session in your product.** Ask an ordinary question,
such as “How does the app load the first screen? Read only.” You should not
need to mention vvkit. To check a fresh session, look for reads of the installed
`framework/methodology.md` and the relevant procedure (for this example,
`framework/disciplines/exploration.md`) before the explanation.

`vvkit status freehand` checks configuration, not a running model. “Live
activation unverified” means the command has not observed a session. If a long
session loses the guidance after compaction, use `/vvkit` or start fresh.
Freehand does not automatically reinsert the instructions on every prompt.
For any client, `vvkit recover` prints a [recovery prompt](integrations/README.md#recover-a-session)
to paste into the affected session without launching another agent.

To update or remove the managed instructions, preview `vvkit update freehand`
or `vvkit uninstall freehand` from the kit checkout, then repeat with
`--apply`. See [installation and recovery](integrations/README.md#portable-installation)
for custom homes, backups, conflicts and retained snapshots.

For all clients, `vvkit status` compares local installation evidence with
this checkout. [Preview native and portable updates](integrations/README.md#local-inventory-and-upgrades)
before making changes. Native staging alone does not switch the plugin.

## Working on an existing project

No onboarding is required. Ask for **`vvkit init`** in chat to get a read-only
orientation to the current project, its architecture and verification routes.
**`vvkit reconcile`** checks current evidence against personal understanding;
it is not a request to rewrite team documents. Both work with the
[terminal launcher](integrations/README.md#terminal-launcher).

Keep the report in the session or, if permitted, [use private notes](docs/project-adoption.md)
outside the checkout. Team requirements, tests and documentation still apply.
Never add vvkit to the product just to preserve personal context.

### Personal knowledge across sessions

vvkit asks before retaining useful decisions. No notebook is created by
installation. If project policy allows private storage **and** sharing with
your client, choose once from the intended checkout:

```sh
vvkit notes --status                    # inspect current mode without reading notes
vvkit notes --policy maintain           # preview; review any existing notebook first
vvkit notes --policy maintain --apply   # allow relevant reads and maintenance
vvkit run freehand                      # or codex / claude; --print previews
```

The first useful save creates the notebook. The agent should preserve durable
rationale and checks, not transcripts. It can miss a task or decline to write;
vvkit does not monitor conversations. New sessions get a reference, never
automatically injected notebook contents. Reading can send text to a model.

Use `vvkit notes --policy read --apply` for an existing read-only reference,
`vvkit notes --policy session --apply` to stop automatic use without deleting
notes, or `vvkit notes --default session --apply` to skip offers on undecided
checkouts. See [discovery, privacy and recovery](docs/project-adoption.md#automatic-discovery).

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
