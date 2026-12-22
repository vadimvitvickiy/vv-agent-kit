# 11. What can we actually observe?

[Diagnostics](06-development-diagnostics.md) and [runtime validation](07-runtime-validation.md)
explain what would discriminate outcomes. The missing step is finding a safe
way to make that observation in an existing product. A runner, installed client
or declared capability is not evidence that a specific journey works.

## Evidence and limits

| Surface | Useful observation | Counterexample to a stronger claim |
|---|---|---|
| Browser | [Retrying assertions](https://playwright.dev/docs/test-assertions) wait for a visible result | The final value appears but the page displayed another account's data in between. Observe transitions if that matters. |
| API | [HTTP 202](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.3.3) accepts processing | A worker fails later. Follow the operation to terminal state and read the consumer's result. |
| Local store | A new reader of the intended database sees committed data | Copying only the main file in [SQLite WAL mode](https://www.sqlite.org/wal.html) can miss committed changes. Prefer the normal reader or a consistent snapshot. |
| Native app | Xcode 27.3 `simctl help` exposes launch, openurl, IO and termination; `xcresulttool help get` exposes test results and logs | Launch is not interaction; a deep link can bypass the failing navigation. No device journey was run for this inventory. |
| SDK or CLI | A host or subprocess exercises the public entry | A callback or zero exit can precede a missing downstream effect. Check the recipient, files or subsequent process as appropriate. |

## Decision

Discover one representative journey, not a catalog of tools. The framework
owns the evidence boundary and when to stop. Stack guidance explains platform
pitfalls. The project owns actual targets, fixtures, access limits and cleanup.
Existing build, test and database helpers do not grant permission to launch,
reset data or inject failures. No mandatory runner, server or fixture format.

A useful discriminating case is a save while a list remains open. Observe the
same subscriber before reopening, then use an independent reader. A stale list
and a lost write can look identical after save; reloading first destroys the
observation that separates them. If only a repository test is available, claim
only that boundary and name the missing running observation.
