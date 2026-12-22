# Swift engineering decisions

Follow the matching guidance before the decision, not the whole directory.
Project rules and the target's actual toolchain govern. Setup is separate.

| Decision | Read |
|---|---|
| Design, write, diagnose or review Swift tests | [Swift Testing](guides/swift-testing/README.md) for framework traps and selection. Keep existing XCTest boundaries. |
| Test shared state, concurrent access or cross-queue callbacks | [Concurrency tests](guides/swift-testing/references/concurrency.md) for worker observation, scheduling and sanitizer checks. |
| Control task completion, cancellation or async timeouts | [Async testing](guides/swift-testing-async/README.md). An async test signature alone is not a trigger. |
| Choose isolation or synchronization | [Swift concurrency](guides/swift-concurrency/README.md) |
| Verify an app or host journey, live UI, relaunch or persistence | [Running app](guides/xcode-builds/runtime.md) |
| Select a scheme, destination, build or runner | [Xcode](guides/xcode-builds/README.md) |
| Add diagnostics, settle an uncovered convention or review a change | [Logging](guides/swift-logging/README.md), [style](guides/swift-style/README.md) or [review](review.md), respectively |

For missing tools or fixtures see [onboarding](onboarding/README.md). This
is not permission to install them or apply example rules to a project.
