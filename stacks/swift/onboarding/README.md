# Swift onboarding

Confirm the real generator, workspace, target, scheme and destination. Prefer
a working project command. For a Swift package without an Xcode project,
verify the package's own build and test commands instead of copying Xcode scripts.

## Choose resources independently

| Need | Project files and checks |
|---|---|
| Xcode build or tests | [build.sh](scripts/build.sh) or [test.sh](scripts/test.sh) with [scripts/lib/common.sh](scripts/lib/common.sh). Select a concrete simulator via `KIT_SIM` and pass the actual `--scheme` to each. Check the scheme includes the changed target. |
| Lint or fix a selected Swift file | [lint.sh](scripts/lint.sh) uses SwiftLint. Adapt [swiftlint.yml](swiftlint.yml) as `.swiftlint.yml` only if needed. Run `scripts/lint.sh path/File.swift`; `--fix` edits files. Respect generated exclusions. |
| Test isolation and concurrency | Select [test support](testsupport/) using the [concurrency guide](../guides/swift-testing/references/concurrency.md). Verify membership and compile the intended test target, not the app. A copied file is not proof. |
| Code navigation | [map.sh](scripts/map.sh) with the shared library. Inspect `scripts/map.sh --print` against the actual manifest. Prefer manual refresh over installing a Git hook. |
| SourceKit-LSP | [setup-tooling.sh](scripts/setup-tooling.sh) with the shared library and `xcode-build-server`. Run after building so raw logs exist. Verify local `buildServer.json` and nonempty `.compile` contain the correct platform flags. Do not commit machine paths. |
| Disk diagnosis | [derived-data.sh](scripts/derived-data.sh) without arguments reports cache usage. Deletion is separate and requires explicit approval. |

Inspect [Brewfile](Brewfile) for dependencies, not as an automatic install.
Tests need `jq` and `xcresulttool get test-results summary`. Check the expected
cases actually ran in the result bundle; an empty selection or all skips fails.
Reports default to `.build/reports`. Preserve diagnostics before retrying.
The runners leave global Xcode preferences unchanged. `KIT_TRUST_BUILD_TOOLS=1`
skips macro and package plugin validation for the invocation. Leave it unset
unless the project explicitly trusts those dependencies and approves bypassing validation.

## Engineering guidance, not setup files

Consult [Xcode builds](../guides/xcode-builds/README.md), [style](../guides/swift-style/README.md),
[concurrency](../guides/swift-concurrency/README.md), [logging](../guides/swift-logging/README.md),
[testing](../guides/swift-testing/README.md), [async testing](../guides/swift-testing-async/README.md)
and [review](../review.md) as needed. [Example rules](../rules/) are not binding project policy.

## If Xcode hangs before compilation

The original Xcode 26 workaround addressed fingerprint revalidation that could
hang **before command-line flags took effect**. Do not assume every Xcode
version or every project needs it. Identify the stalled operation first:
discovery, package resolution or compilation. Check the Xcode version, the
package-resolution log under `KIT_LOG_ROOT`, dependency access and any pending
trust prompts in Xcode. Approve only reviewed dependencies. Discovery and
resolution have separate timeouts (`KIT_DISCOVERY_TIMEOUT`, `KIT_RESOLVE_TIMEOUT`).

Prefer invocation-scoped settings. For Git transport differences try
`KIT_XCODE_SCM=xcode` to select Xcode's built-in SCM independently of trust.
The trust opt-in above applies to early calls too. Neither option changes
existing machine preferences. An unset flag does not undo a global override.

If the early hang persists, the following historical **per-user Xcode**
preferences can affect every project. Inspect and record each prior value
including absent keys with `defaults read com.apple.dt.Xcode KEY`. A successful
run with overrides already present is not evidence that a clean machine works.

| Key | Historical value and scope |
|---|---|
| `IDESkipMacroFingerprintValidation` | `YES` bypasses macro fingerprint validation |
| `IDESkipPackagePluginFingerprintValidation` | `YES` bypasses package plugin fingerprint validation |
| `IDEPackageSupportUseBuiltinSCM` | `YES` selects built-in Git handling, unrelated to fingerprint validation |

Prefer resolving trust in Xcode. Only with explicit machine-owner approval on
an isolated, trusted build account, quit Xcode and set the specific required
key with `defaults write com.apple.dt.Xcode KEY -bool YES`. Relaunch and retry
the same command. Do not restart system preference services from build scripts.
Restore each changed key to its recorded Boolean, or `defaults delete com.apple.dt.Xcode KEY`
only if originally absent. Relaunch and verify the restored values. Never run
these edits as an automatic setup step or blanket workaround for a timeout.
