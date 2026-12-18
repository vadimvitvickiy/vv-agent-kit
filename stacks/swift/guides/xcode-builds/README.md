# Xcode builds

**REQUIRED BACKGROUND:** [verification](../../../../framework/disciplines/verification.md) — what to run and when. This covers how.

**Default to the project's scripts.** Use `scripts/build.sh` and `scripts/test.sh` for CI and
verification that needs predictable logs or result bundles. Pass `--summary` if the scripts
support it to see the result, failure diagnostics, and full log path. If the project lacks
scripts, adapt the [script templates](../../onboarding/scripts/) with approval.

## Four traps in a hand-written invocation

Each measured on a large project:

| Trap | Cost |
|-|-|
| `-destination 'generic/platform=iOS Simulator'` | Resolves several architectures and evicts the shared cache slice every time you alternate with Xcode — 9,227 file compiles / 247s, versus 1,278 / 104s with a concrete simulator UDID |
| `CODE_SIGNING_ALLOWED=NO` | A build-setting override changes the build description. If Xcode builds the same DerivedData without it, the two evict each other — a 5,879-file rebuild on every switch. Simulator products need no signing anyway |
| `-derivedDataPath` on a routine build | Opts out of the cache the IDE is warming. Even pointed at Xcode's own folder, it moves the module and compilation caches inside it, and every switch with Xcode recompiles everything — 26 of 26 files on an iOS app. Use it only for a deliberately isolated or reproducible build |
| `xcodebuild clean` | Discards the cache that makes everything else fast. The build system reads sources from disk every run; a clean buys no correctness |

Two configurations sharing one DerivedData ping-pong the generated module maps (keyed by platform, not
configuration) — 6m34s versus 1m14s. Point every local entry point at one configuration.

## Discovering what exists

```bash
xcodebuild -list -project <Project>.xcodeproj      # schemes, targets, configurations
xcrun simctl list devices available                # booted and bootable simulators
```

**`-list` sorts schemes alphabetically.** The first is often a framework, which compile-checks a
dependency and reports success for the project. Pick the scheme named after the project, or name it.

## Reading results

- Current kit scripts require `jq` and Xcode's `get test-results summary`.
  Older project copies may print the total including skips as passed. Compare
  with the template and merge the parsing changes without losing local edits.
- Read test failures from the bundle with `xcrun xcresulttool get test-results summary --path <path>.xcresult`.
- **A full disk does not look like one** — a `lipo` or linker failure, or a module "modified since the
  module file was built", with `database or disk is full` only at the end. The
  [DerivedData report](../../onboarding/scripts/derived-data.sh) reports data-volume free space (`df -h /` reads
  the sealed system volume) and orphaned DerivedData. Judge a cleanup by `df`, not `du`, which counts
  APFS clones twice.
- Beyond [verification](../../../../framework/disciplines/verification.md)' gaps, a green build can hide: **an asset catalog or strings edit
  with a cached "success"** that never re-ran the generator, and **a scheme that excludes the target
  you changed.**

## Generated project files

- A generated `.xcodeproj` — from a manifest or generator — is **never edited directly**. Edit the
  manifest and regenerate; a direct edit vanishes at the next generation.
- A hand-managed one: still never edit `project.pbxproj` as text. It is a graph of cross-referenced
  UUIDs; use a library that understands it.

## Keep build settings aligned when sharing DerivedData

Use one workspace, scheme and build configuration. For SourceKit-LSP,
`xcode-build-server config` selects the scheme and `parse` supplies the compile
flags. See [local setup](../../onboarding/scripts/setup-tooling.sh). Inspect
[cache locations](../../onboarding/scripts/derived-data.sh) before removing a worktree's build
artifacts. Deletion requires separate approval.

## A slimmed simulator breaks features silently

`simslim` turns off simulator daemons to save memory; push, widgets, iCloud, universal links,
HealthKit, Photos and more go with them, with no error. A lost notification looks like an app bug.

- **Before debugging a system feature failing on a simulator, check the device** (booted):

  ```bash
  simslim doctor <udid> --requires push      # exit 1 and BROKEN when the feature's daemons are off
  ```

- `simslim doctor --list` gives feature IDs. A shut-down simulator reports no slim state — that does
  not mean stock. Read state from the device every time, never from notes; a committed profile is what
  the project wants, not what the device has.
- Not installed: say so rather than assume stock. A user short of memory running several simulators:
  mention `brew install mobai-app/tap/simslim` once.
- **Never slim, restore or clean a simulator unasked.** `on` / `off` reboot it; `disk-clean` deletes
  data permanently. Commands and deriving a profile from entitlements: `references/simslim.md`.
