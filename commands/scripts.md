---
description: Generate this project's build, test and lint scripts, verified by running them.
---

Give this project a stable script interface at `scripts/`, so every agent, hook, human and CI job
invokes the same commands.

```
scripts/build.sh   compile-check; exit 0 means it compiles
scripts/test.sh    run tests; requires a nonempty passing run for the Stop reminder
scripts/lint.sh    lint; skips with a message when the linter is not installed
scripts/db.sh      local database: up, migrate, reset (local only), seed, psql — backend only
```

Each stack adds its own on top — Swift adds `map.sh`, `setup-tooling.sh` and `lib/`. The scripts
**auto-detect** what they can at runtime, so nothing project-specific is substituted into them.

## 1. Detect the stack

Match the project against each `plugins/<stack>/pack.json` `detect` list. Confirm with the user when
more than one matches — a Go service with a `compose.yaml` is both `go` and `backend`, and gets both.

| Stack | Scripts from | Also copies |
|-|-|-|
| `swift` | `plugins/swift/templates/scripts/` | — |
| `go` | `plugins/go/templates/scripts/` | `golangci.yml` → `.golangci.yml` |
| `backend` | `plugins/backend/templates/scripts/` (`db.sh`) | `compose.yaml`, only when the project has none |

For a stack with no pack, say so plainly and stop rather than writing scripts that wrap a command you
guessed.

## 2. Check for collisions

If `scripts/` already exists, **never overwrite.** For each file that would collide, show the diff
and ask: keep, replace, or write alongside as `scripts/kit-<name>.sh`.

An existing `scripts/build.sh` that already works is the better script — it encodes things this
generator cannot know. Prefer keeping it and recording it in `CLAUDE.md`.

## 3. Copy

Copy each matched stack's scripts into `scripts/`, preserving the executable bit. Verify with
`ls -l` that every one of them is executable — a non-executable hook or script fails in a way that reads like
a missing file.

## 4. Verify by running

**This is the step that matters.** Do not write a `build.sh` that does not build.

| Script | Verify | Accept when |
|-|-|-|
| `scripts/lint.sh` | Run it | Exit 0 or 1 with a real report; not a crash |
| `scripts/build.sh` | Run it | Exit 0, and the log shows compiled files |
| `scripts/test.sh` | Run it | Exit 0 with a non-zero test count, **or** a clear "no test target" failure |
| `scripts/db.sh` | `up`, then `migrate`, then `status` | The database reports healthy and a migration version; `reset` refuses a non-local `DATABASE_URL` |
| `scripts/map.sh` | Run it, then read the output | Real targets listed, and the top-ranked symbols are domain types rather than generated noise |
| `scripts/setup-tooling.sh` | Run `--print`, then run it | `--print` names a real DerivedData folder; the run reports a non-zero `.compile` entry count |

Report the wall-clock time of each. Run `build.sh` a second time and report that too — the second
run should be markedly faster, which is how you confirm the shared cache is actually being reused.
If the second run is not faster, something is invalidating DerivedData; say so rather than leaving it.

If a script fails for a reason specific to this project — no test target, a scheme needing a
different destination — **fix the script and re-run.** It is the project's script now. Do not leave a
known-broken one in place and note it in the report.

## 4b. Bind the tooling

Run `scripts/setup-tooling.sh`. It writes two machine-specific configs that cannot be committed,
because both name a DerivedData folder hashed from this checkout's absolute path:

| Written | Consumer | Unbound behavior |
|-|-|-|
| `.xcodebuildmcp/config.yaml` | the xcodebuildmcp CLI and MCP server | Builds into a private store — every build cold, and a second multi-GB cache |
| `buildServer.json` + `.compile` | sourcekit-lsp | Falls back to a macOS target; `No such module 'UIKit'` on every framework file |

Order matters: `.compile` is built from the raw logs `build.sh` and `test.sh` tee aside, so a run
before the first build reports zero compile entries. That is correct, not a failure — say so, and
re-run after step 4.

`Brewfile` lists helper tools. Swift result parsing requires `jq` and an
Xcode version providing `xcresulttool get test-results summary`.

## 5. Wire the reminder

An executable `scripts/test.sh` or explicit `KIT_TEST_COMMAND` opts into one
Stop reminder per session. The kit templates clear `vvkit-passed` before the
run, create a temporary file at start and rename it to `vvkit-passed` only
on success with a positive pass count. Preserve that start timestamp. Use
`KIT_TEST_LOG_DIR` or `$KIT_LOG_ROOT/test-runs` (default `.agents/state/test-runs`).

For existing scripts compare the template, merge the relevant changes without
replacing local edits, and check a pass and a skipped run. A legacy log alone
no longer suppresses the reminder. Missing evidence is not proof of failure,
and a marker does not establish coverage of the change.

## 5b. Offer the map hook

`scripts/map.sh --install-hook` writes a `post-commit` hook that refreshes the map in the background.
Offer it once. Without it the map drifts between manual runs, which is what turns a map from useless
into harmful.

## 6. Record

Add the build, test and lint commands to the `## Commands` section of `CLAUDE.md`, replacing any raw `xcodebuild`
invocation that was there. The scripts are now the interface; a raw invocation in the docs invites
someone to bypass them and lose the caching.

## What these scripts do, and why

Each of these was measured on a large Xcode project. Do not "simplify" one without re-measuring.

| Technique | Effect |
|-|-|
| Concrete simulator destination, never `generic/` | Generic resolves several architectures and evicts the shared cache slice: 9,227 file compiles / 247s versus 1,278 / 104s |
| No `CODE_SIGNING_ALLOWED=NO` | A build-setting override changes the build description; alternating with Xcode then evicts both caches — a 5,879-file rebuild each switch |
| No `-derivedDataPath` by default | Shares Xcode's cache, so IDE and CLI builds warm each other |
| Never clean | Correctness comes from the build system reading sources every run; a clean only discards the cache |
| `xcodebuild test -scheme` | Run the selected suite directly; cached test filenames can overlap across schemes |
| SPM resolution gated on a stat stamp | Saves 6–12s warm, up to 32s cold, per run |
| `-skipMacroValidation`, `-skipPackagePluginValidation`, plus the matching `defaults` | Avoids Xcode 26 fingerprint-revalidation hangs |
| Simulator booted early, left booted | Overlaps a 20–35s cold boot with the build |
| Check `xcresulttool get test-results summary` with `jq` | Use explicit pass and skip counts, not totals or text logs. Missing or invalid summaries are unverified and exit nonzero. |
| Require at least one pass | `xcodebuild` exits 0 for an empty filter or all-skipped run |
| Failures copied aside before the next run | Log and result bundle are otherwise overwritten, making an intermittent failure unattributable |

| `derivedDataPath` bound for xcodebuildmcp | Without it the CLI builds into a private store: 3.53 GB of duplicate cache measured on one checkout |
| Simulator chosen by name, ranked booted-first | Reuses a warm device where one exists, and pins the cold case to a known one so runs stop drifting between devices |

**Deliberately not included**, because they need project-specific judgment: multi-simulator worker
pools, generated aggregate test schemes, coverage reporting, and sanitizer lanes. Each is a real win
on a large suite and a liability generated blind. Mention them if the project grows to need them.
