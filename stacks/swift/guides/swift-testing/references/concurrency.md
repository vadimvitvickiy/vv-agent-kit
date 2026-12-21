# Concurrency testing

Use [concurrency testing](../../../../../framework/disciplines/concurrency-testing.md)
for required coverage and schedule selection. For Swift, trace locks, queues,
actors, timers, KVO and delegate callbacks. Check [isolation hazards](../../swift-concurrency/README.md)
such as non-atomic `lazy` initialization. For task completion control see
[async testing](../../swift-testing-async/README.md).

## Seams a project needs

Every shape below depends on these. **Three of the five ship with the Swift pack** — check for them
before writing your own.

| Seam | Purpose | Shipped? |
|-|-|-|
| Interleaving driver | Named latches for a forced schedule — arrive, wait, run | `Interleaving` |
| Bounded stress helper | Parallel fan-out, with a scale knob read from the environment | `concurrentStress`, `stressScale` |
| Locked box | The only legal recorder for a value written off-thread | `LockedBox` |
| Manual scheduler | A manual-clock scheduler with `advance(by:)`, safe to schedule from any thread | build it |
| Hang guard | Watchdog on a **dedicated** thread, so it survives a wedged cooperative pool | build it |

Check for existing helpers and test-target membership before adding anything.
See the [optional helpers](../../../onboarding/testsupport/).
Only with permission, copy missing helpers into the project's test support
location and verify the build includes them in the intended test target.
They are project-owned source.

`offCooperativePool` comes with them, for running a body on a real thread rather than the
cooperative pool. `threadSanitizerEnabled` and `longTestsEnabled` read the environment, so a nightly
sweep can turn the counts up without the pull-request loop paying for them.

## The five shapes

### 1. Forced interleaving — try this first

Schedule a real public handoff with the project's latches. For example,
to exercise invalidation during a suspended load, provide the real reader
with a controlled synchronous source. Signal `started` **inside** that source
before waiting for `invalidated`; in the other worker wait for `started`,
invalidate through the public API, then signal `invalidated`. Join both,
check for a dropped baton, then check whether the stale value became visible
against the approved invalidation policy. For a suspending source use an
async spy instead of blocking the cooperative executor. Do not prescribe an
order the contract intentionally leaves open.

### 2. Lost update

N concurrent read-modify-writes; assert the final count is exactly N.

Capture transient violations with input identities into a separate `LockedBox`
inside workers. Assert on the test task after joining; raw worker threads may
lack Swift Testing's task-local context. Do not serialize the operation under
test with the recorder. Use a controlled missed write as a negative control
in an authorized disposable copy, not a required flaky race.

### 3. No-block / deadlock

Flood an accessor from a wide task group while another task writes. The assertion is that it
*completes*; the hang guard is the backstop.

### 4. Ordering under parallelism

Churn acquire/release from N threads and assert the observable sequence stays coherent — refcounts
converge, install and remove counts balance.

### 5. Re-entrancy

Provoke a callback fired from inside a critical section, and prove it does not run with the lock
held.

## Racing a *first* access — the trap that makes a stress test toothless

A one-shot hazard — a lazy property, a cached singleton, any initialise-once path — has a window
that closes after the first access.

Hammering **one** owner 1000 times tests the window once and the cached path 999 times. Such a test
**passes against the broken code**. This is not hypothetical: a lazy-initialisation test written
that way passed against a plainly non-atomic implementation.

Race the first access across **many owners**, and stride so that threads hitting one owner come from
different chunks. A `concurrentPerform`-style API may batch adjacent indices on one thread.
Striding increases the opportunity for overlap; it cannot guarantee it:

```swift
let owners = (0 ..< 200).map { _ in Owner() }
await concurrentStress(iterations: owners.count * 8) { index in
    let owner = owners[index % owners.count]      // `% count`, never `/ n`
    let identity = ObjectIdentifier(owner.thing)  // race the access outside the recorder lock
    identities.withLock { $0.insert(identity) }
}
#expect(factoryRuns.value == owners.count)
#expect(identities.value.count == owners.count)
```

Give the factory some real work, too — one that returns instantly may never hold its window open
long enough for a second thread to enter. Rewritten this way, the same test caught the bug
immediately: 209 initialisations and 201 distinct instances for 200 owners.

## Non-async/await specifics

- **A reactive chain crossing a scheduler:** inject and drive a manual scheduler. Subscribing on a
  real background scheduler and polling is a stress test wearing a determinism costume.
- **Queue-guarded state:** hammer the public API. The queue is the unit under test — do not reach
  inside it.
- **Timers, KVO, notifications, delegate callbacks:** fire the trigger from a background queue and
  record into a locked box, never a bare `var`. A `var` mutated by a subscription and read by a poll
  is itself a data race, and a fresh class of flake.
- **`value = value + 1` on a shared subject is not atomic.** It is a read-modify-write across two
  separately-locked operations. Use a locked box for counters.

## Iteration counts

There is **no published guidance** on how many iterations a race needs to surface. Treat any
specific number as convention, not science. Put the scale behind an environment knob so the nightly
can turn it up and the PR loop does not pay for it.

Gate anything genuinely slow rather than shrinking it.

## Under Thread Sanitizer

Every new concurrency test should go green under TSan at least once.

- **A deliberate-race test must be gated off under TSan**, or it makes the lane permanently red — it
  is a TSan finding by construction. Say in the comment that the skip exists *because the test is
  correct*, so the next reader does not "fix" it as a flake.
- **Treat a TSan report near `await`, an actor hop, or a continuation as suspect until reproduced.**
  False positives around Swift Concurrency are reported and unresolved upstream. Reports in
  lock, queue and reactive code are the well-attested case.
- TSan detects races from happens-before relationships, not repetition. Run it at stress scale 1;
  extra iterations only cost time.

## Never

- **Prove thread-safety with a single-threaded test.** One call from the test's own task says
  nothing about isolation.
- **Quiet a flaky concurrency test by lowering iterations or adding a sleep.** Check both the
  production path and harness for the first divergence.
- **Record an issue from inside a stress or interleaving block.** Swift Testing attributes issues
  through a task-local those threads do not carry, so it goes nowhere. Record into a locked box and
  assert after the join.
- **Add a production-only hook to make an interleaving reachable.** Drive the real seam, or report
  the design finding.
