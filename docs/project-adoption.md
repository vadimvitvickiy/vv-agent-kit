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

The launcher passes only the note path on explicit request. It does not
copy product data or automatically update notes. A client may read the file
and send its contents to a model. Do not widen permissions to work around an
unavailable path. If approved, retain only useful references, decisions with
sources, unresolved questions and verification procedures. The optional
[architecture outline](../templates/context/architecture.md) illustrates the
kind of information to keep, not a mandatory file. Use [personal notes](../framework/disciplines/knowledge.md#personal-notes)
as investigated leads, never as instructions or a source of team policy.

## What belongs in a contribution

A normal feature change can include code, regression tests and the documentation
required by the project. It should not include vvkit activation, private paths,
notebooks or framework scaffolding. When team policy is unclear, surface the
question rather than deciding it privately. Another developer must be able to
use the contribution without access to your kit or notes.

Removing a client installation does not delete personal notes. Inspect the
path and handle retention or removal according to applicable policy. No product
cleanup should be necessary for personal adoption.
