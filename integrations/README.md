# Standing instructions

Pick **one** path per client. The [manual entry](../START.md) always works
without an integration. Neither installation nor delivery proves adherence.

## Portable installation

From a trusted checkout or a permanent standalone export, preview first:

```sh
./vvkit status
./vvkit install freehand
./vvkit install freehand --apply
./vvkit status freehand
```

Substitute `codex` or `claude` for a file-based fallback **instead of** the
native plugin. Omitting the client previews all three locations. This checks
files, not whether the client is installed. Always check the displayed home;
`FREEHAND_HOME`, `CODEX_HOME` and `CLAUDE_CONFIG_DIR` override the defaults.
Use a personal client home outside the product. Modifying operations refuse
managed destinations inside a Git checkout. Check non-Git project boundaries yourself.

- A checkout exports a standalone snapshot to `CLIENT_HOME/vvkit/VERSION`.
  A standalone export is referenced in place: keep its path stable. Do not
  register from inside a disposable client plugin cache.
- Prepends a marked [activation block](../framework/activation.md) to the
  client's user `AGENTS.md` (`CLAUDE.md` for Claude). No trust settings,
  client commands or product files are changed. Inspect existing instructions
  and manually reconcile legacy references, overrides or managed policy.
- Freehand also gets personal `vvkit` and `vvkit-knowledge` skills. Use `/vvkit` to recover after
  compaction if context is missing. Recovery alone does not resume a task.
  Updating migrates an unchanged older skill; personal edits block replacement.
  Freehand supplies user instructions and
  skill descriptions at session start, not on every prompt. A trusted project
  can shadow a global skill with the same name. Start a fresh session after
  changes. There is no automatic Freehand compaction hook here.
- From the new checkout or stable export, run `./vvkit update freehand` to
  preview a replacement, then add `--apply`. Use `./vvkit uninstall freehand`
  with the same preview/apply sequence to remove the block and both managed skills.
  Removal of an intact owned block leaves native registrations alone, even
  if an abandoned cache prevents normal inventory. Modified blocks and symlinked
  entries require manual reconciliation. Keep old snapshots until no sessions
  reference them; removal never recursively deletes these directories.
- Avoid concurrent edits. The manager rechecks before writing, rejects another
  client's block and prints private `.bak` recovery paths beside changed files.
  Review those copies before removing them; they may contain personal rules.
  A final comparison is not a lock against simultaneous external writes.
  If Freehand setup is interrupted, rerun the same command with the original
  kit version. A pending receipt identifies the intended skill change without
  storing the instructions. Unexpected skill edits still require review.

## Native lifecycle delivery

The Codex and Claude plugins supply the [methodology](../framework/methodology.md)
on `SessionStart`, including resume or compaction where supported. On
`UserPromptSubmit` and `SubagentStart` the handler supplies only the activation
rule and trusted methodology path. If context is missing, read that file before
acting. A child still needs the applicable project rules and authorized brief.
The workflow, disciplines and [stack resources](../stacks/README.md) remain on
disk. Hook support, trust and sandbox access vary with the client and version.

## Recover a session

| Delivery path | Fresh session | Resume or compaction | Child task |
|---|---|---|---|
| Freehand 0.1.6 portable | Global instructions at start | Do not assume replay; use `/vvkit` if trusted, or the prompt below | Supply the trusted path and scoped assignment explicitly |
| Codex or Claude native | Full methodology on trusted `SessionStart` | Full only if that event fires again; a prompt reminder points back to the file | Short reminder only if `SubagentStart` fires |
| Other portable entry | Depends on client loading its instructions | No lifecycle hooks from vvkit | No inherited context assumed |

When automatic delivery is missing, run `./vvkit recover` from the trusted
checkout or export you intend to use. Check the path and paste the printed
prompt into the affected conversation. It never invokes a client, reads a
transcript or changes settings. Use it instead of a shadowed `/vvkit` skill.
Confirm the methodology and applicable project instructions were actually
read. Then restate the intended task and its limits. If the kit is inaccessible
or the client retained conflicting versions, stop and resolve that first.
Restoring instructions cannot restore prior permissions or prove a write succeeded.

A fixture invoking hooks with `resume` or `compact` verifies the response,
not that a particular client emits or delivers the event.

## Optional Swift test discovery

The default export includes the [knowledge adapter](skills/vvkit-knowledge/SKILL.md). To add the `writing-swift-tests` adapter,
use **one** of these commands **instead of** the corresponding default export
below. Use a new destination. Nothing is installed by exporting.

```sh
python3 integrations/package.py codex "$HOME/vvkit-local/codex" --swift-testing-skill
python3 integrations/package.py claude "$HOME/vvkit-local/claude" --swift-testing-skill
```

The [adapter](skills/writing-swift-tests/SKILL.md) advertises Swift test work
and points back into its own installed bundle. It adds no hooks or permissions.
Discovery depends on client version, settings and the request. After installation
check the client's skill list and inspect which guidance a normal request
actually retrieves. Explicit invocation only establishes availability. The
[portable route](../framework/disciplines/testing.md#select-the-applicable-checks)
works independently; standalone needs no skill or native client.

## Build one local distribution

From a clean, trusted Git checkout with a trusted Python 3.9+ on macOS or Linux, pick
one command. Use a new directory outside the checkout. The exporter copies
tracked working files under `framework/`, `stacks/`, `templates/`, the entry,
license and delivery files. It does not configure any client or touch projects.
Keep the output at a stable path. The source checkout itself is not a marketplace.

```sh
python3 integrations/package.py codex "$HOME/vvkit-local/codex"
python3 integrations/package.py claude "$HOME/vvkit-local/claude"
python3 integrations/package.py standalone "$HOME/vvkit-local/standing"
```

Install **one** route per client. Check for earlier versions of vvkit first;
do not stack competing instructions. Review the installed hook and its
[local reader](context.py) before enabling it. Export on the installation machine. The plugin pins the exporter's absolute
Python path and uses isolated mode without site imports. Use a stable interpreter
outside project directories. Review the interpreter, hook and bundle location;
re-export if the interpreter moves. The reader consumes no prompt input, loads
only packaged guidance and makes no network requests. Normal client processing of the resulting context still applies.

### Codex

```sh
codex plugin marketplace add "$HOME/vvkit-local/codex"
codex plugin add vvkit-engineering@vvkit-engineering
codex plugin list --marketplace vvkit-engineering --json
```

In an interactive session inspect `/hooks` and review the exact plugin
handlers for all three events. An installed and enabled plugin can still have an
untrusted or disabled hook. Approve only after inspection; do not generate or
copy trust records. Open a new session. Check again after updates. See
[hook trust and plugin support](https://developers.openai.com/codex/hooks/).

### Claude Code

```sh
claude plugin validate "$HOME/vvkit-local/claude"
claude plugin marketplace add "$HOME/vvkit-local/claude"
claude plugin install vvkit-engineering@vvkit-engineering --scope user
```

Check plugin enablement and `/hooks` in a fresh session. Respect workspace
trust and managed restrictions. See [prompt hook semantics](https://code.claude.com/docs/en/hooks#userpromptsubmit).
Validate live delivery separately from manifest validation.

### Freehand or another standing-instruction reader

```sh
python3 -I "$HOME/vvkit-local/standing/context.py" --standing
```

Review the output, then merge it into the client's existing user instructions
with permission. For Freehand this is `AGENTS.md` under `FREEHAND_HOME`
(default `~/.freehand`). Preserve other rules; never redirect over an existing
file. Do not commit machine paths in project instructions. Freehand loads this
at session start, **not** per prompt. Refresh the block after moving or updating
the bundle, then start a new session. A client with no standing mechanism
requires an explicit reference to `START.md`.

## Session-only use

Keep the kit outside the target project. With a trusted launcher on PATH,
`vvkit run freehand`, `vvkit run codex` or `vvkit run claude` passes a personal activation request
as the initial prompt. Use `--print` to inspect it. `vvkit run` still
prints a prompt to paste. **Change from 1.11.1:** `vvkit run freehand` now
launches the interactive terminal client. Freehand 0.1.6 accepts a positional
first message; if sign-in is needed check the prefilled input. This is not a
headless task or a resume command. Freehand's notification hook does not
supply model context. Initial arguments can appear in process listings and
client history. No client settings are edited by the launcher.
The client may maintain its own history, permissions and settings. This does
not disable existing integrations, enforce a sandbox or guarantee delivery
after compaction. Check the actual session and use [recovery](#recover-a-session)
if necessary. Never add a repository fallback or override the team's entry.

See [personal notes](../docs/project-adoption.md) for optional `--with-notes`.
Without that option only [opted-in discovery](../docs/project-adoption.md#automatic-discovery) supplies a path.

## Terminal launcher

With standing instructions active, send `vvkit init` directly **in chat**.
Use `vvkit reconcile` to compare personal knowledge with current sources.
Neither requires a terminal command. A plugin installation does not edit your PATH.
For a shell command, put the checkout or a standalone export on PATH, or
symlink its `vvkit` executable into a personal bin directory. For example,
after the standalone export above, in your own shell:

```sh
export PATH="$HOME/vvkit-local/standing:$PATH"
export VVKIT_CLIENT="/absolute/path/to/your-client"
cd /path/to/project
vvkit init
```

Use a trusted Python 3 and a client that accepts the initial request as its last
argument. `VVKIT_CLIENT` is one executable, not a shell command. Without it,
the launcher asks for a client interactively. `vvkit init -- CLIENT ARG...`
overrides it with an explicit argument list. For example, `vvkit init -- codex`
starts the interactive client in the current project. Its own trust, data
handling, sandbox and approval settings apply. The launcher does not enforce a
sandbox. For a strict read-only assessment select the client's read-only mode.

Both commands accept the same client options. `vvkit init --print` or
`vvkit reconcile --print` prints a request for a client that can read the
same filesystem. It never launches a client. Keep the bundle together and use
a trusted path outside the target project. When using a plugin and launcher
together, keep them on the same release. For manual use without a launcher,
open the [entry](../START.md) and ask for `vvkit init`.

## Check activation from a project

1. Check the installed version, enabled state, trusted handler and interpreter.
   Check that the selected client's sandbox can read the installed files.
2. In a trusted scratch project with ordinary project rules, request an
   explanation without naming the kit. Follow with a read-only review request.
   For native hooks, check the `vvkit — standing instructions` header and
   final methodology section at startup, then distinct short activation
   reminders on both requests. Check recovery separately after compaction.
   Inspect client context or local events if available. Do not publish
   transcripts. A hook preview alone cannot prove live delivery.
3. Check behavior separately. Did the reader use the relevant procedure,
   respect the project rules and stop at the requested result? Missing evidence
   is unverified. A tool call or a correct answer alone doesn't prove delivery.

The hook is synchronous and does not block work on a missing document. If
inactive, truncated or unavailable, use the manual entry until corrected.
Only the named events that the client actually fires are covered, not every
background task, delegated session or internal model call.
No integration guarantees that an assistant follows the supplied guidance.

## Local inventory and upgrades

Run `./vvkit status` and `./vvkit update` from a **trusted checkout**. Both
are offline previews. Versions are compared with this checkout, not GitHub.
Inventory recognizes standard local Codex configuration and cache layout,
Claude's installed plugin registry and portable blocks. It reports file hints,
not effective settings, hook trust or live activation. Nonstandard syntax,
multiple scopes, legacy registrations and changed paths may require manual
inspection. Do not overlay a native installation with a portable block.

For portable updates, use the [preview and apply sequence](#portable-installation).
For native plugins `./vvkit update codex --apply` (or `claude`) **only stages**
a fresh marketplace under `CLIENT_HOME/vvkit-native/VERSION`. It retains the
optional Swift skill when detected. Standalone bundles cannot export plugins.
Claude registration and scope changes remain manual; follow the next section.

For an enabled local Codex plugin already installed from that versioned layout:

```sh
./vvkit update codex --switch-native
./vvkit update codex --switch-native --apply
```

Close competing sessions and use a trusted Codex executable. Preview checks
local settings, cache and marketplace files against a temporary export; the
CLI check runs only with `--apply`. Even at the same version, switching checks
the installed payload and enabled state. It never grants trust. Live delivery
still requires a fresh session.

For an upgrade, retain both exports. The switch backs up configuration,
changes the local marketplace source and verifies the new plugin and cache
before replacing the single exact backtick-quoted fallback methodology path,
if present. Resolve multiple paths or nonstandard registrations manually.

**Interrupted switch:** The operations are not atomic. A private
`.vvkit-codex-pending` receipt in the Codex home identifies the previous
version and a checksum of the intended transition. From the same trusted kit,
repeat the preview and apply commands above. The manager recognizes the old
or new source and fallback, checks existing cache contents and completes the
remaining steps. It refuses to overwrite unrelated edits. An unrecognized or
partial cache, changed settings or missing exports require manual inspection.

For manual recovery inspect `codex plugin marketplace list` and `codex plugin
list --marketplace vvkit-engineering --json`. Compare the local source and
fallback with the private backups. Restore only affected paths and reinstall
from the selected intact export if needed. Never overwrite newer settings or
trust records. Clear a pending receipt manually only after independently
confirming consistent registration, cache and fallback. Repeat status and
fresh-session checks.

## Update and remove a native plugin

For a manual upgrade use the staged export or export to a new directory. Record the current scope and enabled state.
Replacing a marketplace **does not update a cached plugin**. Remove the old
`vvkit-engineering@vvkit-engineering` installation with `codex plugin remove`
or `claude plugin uninstall` in the original scope. Remove only its local
marketplace (`codex plugin marketplace remove vvkit-engineering` or
`claude plugin marketplace remove vvkit-engineering`). Repeat installation
from the new path, preserving scope and enablement. Review the new hook.

Compare the version in the new bundle's `VERSION` with the installed plugin
list and the delivered `vvkit — standing instructions v…` header. Locate the
installed root from the hook source. Compare `diff -r NEW_BUNDLE/vvkit-engineering
INSTALLED_ROOT` and check executable permissions; investigate differences.
Confirm the delivered text after the header matches the new `framework/methodology.md`
through its final line. Repeat activation checks in a fresh session. Treat stale
or missing evidence as unverified, not a successful upgrade.

For removal disable the plugin and remove its marketplace
(or only the merged block). Start a new session; previous conversations may
retain supplied text. Never remove unrelated project or user settings.
