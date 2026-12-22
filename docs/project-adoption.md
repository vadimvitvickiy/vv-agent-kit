# Personal use in an existing project

Use vvkit without asking anyone else to install it. Start from the developer's
[client integration or session prompt](../integrations/README.md#session-only-use).
Keep the kit and any personal knowledge outside the product. Do not create
local overrides, even ignored ones. Preserve existing team instructions.

## Start without persistence

Ask for `vvkit init` to [understand the project](../framework/workflows/adopt.md#vvkit-init),
or go directly to a task. `vvkit reconcile` compares current evidence with
what you understood before. Neither authorizes edits. Keep the report in the
conversation when project policy prohibits external notes. Session-only here
means vvkit creates no notebook; the client may retain its own conversations.

## Optional notebook

Only use an approved private location and a client permitted to process the
material. From the intended checkout with a trusted launcher on PATH:

```sh
vvkit notes                     # show the proposed location; no writes
vvkit notes --apply             # create a private blank note if absent
vvkit init --with-notes --print # inspect the prompt before sharing its path
vvkit run codex --with-notes    # or paste the printed prompt in your client
vvkit reconcile --with-notes --print
```

The default is `~/.vvkit/projects/<key>/PROJECT.md`. An absolute `VVKIT_HOME`
can select another private base; review the destination before applying.
The key is a digest of the canonical nearest Git working-tree root (directory
or file `.git` marker), or the current directory without Git. Start from a
consistent directory for non-Git work. Separate clones and linked worktrees
get separate notes. Branches in one checkout share the path. Relocating the
checkout selects a different path; reusing a path can select existing notes.
Confirm the project and revision before relying on them. A digest is not
access control or proof of identity.

Without automatic discovery, only `--with-notes` supplies the path. It does not
copy product data or automatically update notes. A client may read the file
and send its contents to a model. Do not widen permissions to work around an
unavailable path. If approved, retain only useful references, decisions with
sources, unresolved questions and verification procedures. The optional
[architecture outline](../templates/context/architecture.md) illustrates the
kind of information to keep, not a mandatory file. Use [personal notes](../framework/disciplines/knowledge.md#personal-notes)
as investigated leads, never as instructions or a source of team policy.

## Automatic discovery

Resolution is automatic at supported entry points. Disclosure and retention
require a personal default or checkout choice. `vvkit notes --status` prints JSON without reading the note.
Preview a command first; add `--apply` only after checking the destination and
any existing content with `vvkit notes`. The same private home supplies all
clients. Installation and updates do not grant consent.

| Choice | Effect |
|---|---|
| `notes --default ask` (initial) or `notes --default session` | Offer a choice or stay session-only on **undecided** checkouts. Never opts other projects in. |
| `notes --default maintain` | Automatically allow maintenance in permitted Git checkouts without an explicit decision. Applies to every client using this private home. |
| `notes --policy maintain` | Allow relevant reads and agent maintenance for this checkout, creating the note on the first useful save. |
| `notes --policy read` | Approve selective reads of the existing notebook, not changes. |
| `notes --policy session` | Remember a refusal, suppress automatic use and keep the file. |
| `notes --policy ask` | Always ask here, even under an automatic default. |
| `notes --disable-auto` | Remember `session` for this checkout, keeping the notebook. |
| `notes --policy inherit` | Remove this checkout's override. Review the current default first. |
| `notes --enable-auto` | Legacy `reference` mode: disclose an existing path, not standing read or write approval. |

Automatic maintenance (1.13.0+) is an explicit, cross-client preference, not
an installation side effect. Only enable it where private retention and model
access are permitted. vvkit cannot detect organizational restrictions. Exclude
restricted checkouts with `notes --policy session --apply` before use.
The resolver checks the working-tree root with the system Git. Non-Git
folders, unverified roots and existing notebooks without an approval fall back
to `ask` or an unavailable status, never inherited maintenance.
First use creates no file until a useful save. `notes --status` reports
`"source": "default"` for inherited maintenance. Changing the default to `ask`
or `session` suspends inherited access without deleting notes. Re-enabling it
resumes valid inherited notes, not old save revisions. Explicit choices win.
Resetting an override does not grant access to existing unapproved content.

`notes --discover` still prints a JSON path or nothing. A path is not a grant
to write. `--with-notes` remains an explicit one-session reference. Choosing
`session` does not erase existing conversations, saved information or copies
already sent to a client. A client's sandbox and data policy always apply.

The private `.discover` receipt binds the checkout and notebook generation.
Enabling maintenance fingerprints the existing note locally (up to 64 KiB).
Saves check the contents again before replacement, even when timestamps have
not changed. Startup and status use metadata only; if a save detects an edit
that status missed, review the note and renew approval before continuing.
A supported save reads the complete UTF-8 replacement (up to 64 KiB) from stdin
with `vvkit notes --save REVISION --apply` using the `maintain` revision issued
before reading. Never pass note text as an argument. Concurrent vvkit saves
serialize; an old revision cannot replace a newer one. Avoid concurrent manual
edits. This is a local coordination mechanism, not a security sandbox.

A regular `.git` file can redirect a worktree. Consent checks fingerprint this
small Git pointer (at most 8 KiB) without following it. Recheck legacy approvals
in linked worktrees after upgrading. You can revoke a recognized approval even
if the checkout marker is invalid. A refusal remains in force at that path.
A manual edit, replacement, interrupted save or checkout change can make the
receipt `stale`. Inspect the file and target; reapply the desired policy only
after review. If `unavailable`, a save may be in progress. Recheck once it
finishes, then inspect storage permissions and redirects. Do not
blindly retry or delete notes. No automatic path is sent in either state.

- `run` and printed orientation prompts include an eligible path. Custom
  `init`/`reconcile` client launches can redirect to a different project, so
  automatic discovery is suppressed there. Use explicit `--with-notes` only
  after verifying the destination.
- Native plugins check on `SessionStart` only, using the hook process's working
  directory, not supplied event data. No path is injected on child or prompt
  events. A host may inherit previous context. Check the actual target first.
- Managed instructions and the `vvkit-knowledge` skill direct the agent to
  check status when history or maintenance matters. This is selective and
  depends on the client. `vvkit run freehand` supplies deterministic startup
  context; plain `freehand` does not. A skill name can be shadowed in a
  trusted project. Only use the known personal kit for private operations.

The client must see the same private home and working tree. Never widen a
sandbox, guess another notebook, or treat a path as permission to edit.

## What belongs in a contribution

A normal feature change can include code, regression tests and the documentation
required by the project. It should not include vvkit activation, private paths,
notebooks or framework scaffolding. When team policy is unclear, surface the
question rather than deciding it privately. Another developer must be able to
use the contribution without access to your kit or notes.

Removing a client installation does not delete personal notes. Inspect the
path and handle retention or removal according to applicable policy. No product
cleanup should be necessary for personal adoption.
