# Testing asynchronous and competing work

Apply alongside the [test acceptance criteria](testing.md#the-acceptance-filter).
These checks apply at any test scope. In design or review, identify required
observations and gaps without executing the scenario.

## Decide what can overlap

Trace who can access the changed state, from where and over what lifetime.
When adding or changing state reachable across threads, queues or isolation
domains, ship a concurrency regression for the affected guarantee. Include
callbacks, timers and observers even without async syntax. Also protect
ordering across suspension points on a single executor when it matters.
Asynchronous syntax alone does not require a stress test.

Name the competing actions, allowed results, forbidden effect and point when
it can be ruled out. Separate missing completion from wrong state. Choose the
least variable check that reaches the hazard:

1. **Controlled completion.** Observe a real request arriving, hold the response,
   then release, cancel or fail it deliberately. For competing outcomes exercise
   each consequential winner. Await actual completion; cancellation requested is
   not cancellation observed. Bound the wait and release blocked work on failure.
   For delays use [one timeline](../references/testing-flows.md#account-for-time-and-effects).
2. **Forced interleaving.** Pause at the vulnerable boundary, perform the
   competing action and resume. Establish each arrival before proceeding. A
   start barrier alone does not force overlap inside an operation. If a necessary
   seam is missing, report it; don't add production hooks only for tests.
3. **Bounded contention.** For a schedule you cannot control, race real callers,
   verify participation and join them before concluding. For first access,
   start cold with fresh owners across trials; repeated calls on one warmed
   instance exercise initialization only once. Report the schedules or load
   actually exercised. A pass cannot prove race freedom.

## Choose the failure to expose

| Hazard | Distinguishing observation |
|---|---|
| Lost or torn updates | Use distinct inputs; account for individual values and identities, not just totals. Capture transient violations safely. |
| Deadlock or starvation | Require progress within a justified bound; the watchdog must run independently of the resource that can stall. |
| Ordering | Observe effects through completion, including duplicates, late delivery and cleanup. Permit all valid orders. |
| Re-entry | Trigger the nested call or suspension and resume with changed state. Check completion and invariants, not a particular locking strategy. |

Use a known failure or an authorized isolated negative control to show the
check discriminates. Never require an uncontrolled race to fail on every run.
A guessed sleep, smaller workload or relaxed timeout is not a fix. Investigate
intermittent failures, including possible harness faults. Use applicable race
diagnostics and report skipped or unsupported checks separately.
