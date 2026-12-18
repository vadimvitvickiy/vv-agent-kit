# Stack guidance

Apply only the material relevant to the target. Project rules determine
which tools and conventions apply. These are ordinary documents and examples;
read scripts before adapting them, including their effects on local settings.
Do not overwrite existing project tooling or change permissions implicitly.

## Swift

- [Style](swift/guides/swift-style/README.md), [concurrency](swift/guides/swift-concurrency/README.md), [logging](swift/guides/swift-logging/README.md) and [review](swift/review.md).
- [Testing](swift/guides/swift-testing/README.md), [asynchronous tests](swift/guides/swift-testing-async/README.md) and [concurrency tests](swift/guides/swift-testing/references/concurrency.md).
- [Xcode builds](swift/guides/xcode-builds/README.md), [sample rules](swift/rules/) and [templates](swift/templates/). Keep `scripts/lib/common.sh` with the scripts that source it.

## Go and backend

- [Go](go/templates/): build, lint and test scripts and an example lint configuration.
- [Backend](backend/templates/): local database and Compose examples. Verify the destination and permissions before any operation affecting data.

For scripts using `KIT_LOG_ROOT`, local output defaults to `.build/reports`.
Adapt [ignore patterns](../templates/gitignore.fragment) to the project rather
than replacing existing rules. Verify the intended target and actual test counts.
