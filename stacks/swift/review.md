# Swift review

Apply the [review discipline](../../framework/disciplines/review.md) to the supplied diff.

**Correctness first:**

- Force-unwraps and force-casts on values that can be nil in practice.
- Retain cycles — an escaping closure capturing `self` strongly, a delegate that isn't `weak`, a
  timer or observer never invalidated.
- Main-thread violations — UI touched off the main actor, or `@MainActor` isolation crossed without
  an `await`.
- `Sendable` gaps — mutable state crossing an isolation boundary, `@unchecked Sendable` without a
  stated invariant, `nonisolated(unsafe)` used to silence rather than to assert.
- Non-atomic read-modify-write on shared state, including `lazy` reachable from two threads.
- Actor reentrancy: state read before an `await` inside an actor and relied on after it.
- Error paths that swallow the error, or `try?` discarding a failure that matters.
- For [Swift tests](README.md), verify assertions observe the promised result
  on the test task and that callbacks run within the observation window.
  Check that a fresh subscriber or preloaded fixture isn't masking a lost update.

**Then conventions:**

- Hardcoded user-facing strings that should be localized.
- Missing accessibility labels on interactive elements.
- Credentials or tokens in `UserDefaults` rather than the Keychain.
- Member ordering and comment limits — see [swift-style](guides/swift-style/README.md) and [comments](../../framework/disciplines/comments.md).
- A behaviour change shipping without a test — see [testing](../../framework/disciplines/testing.md).
