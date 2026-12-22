# Observe a running Apple application

Start with the [intended observation](../../../../framework/disciplines/verification.md#find-a-runnable-observation).
Use the project's existing scheme, host, fixtures and authorized destination.
For an SDK, drive its public entry in the consuming host. A package test alone
cannot establish host lifecycle behavior.

## Pin the target before interacting

Match the exact build, bundle identifier, OS and simulator UDID with the
project's run or test report. Check `xcrun simctl list devices available` and
`xcrun simctl get_app_container "$UDID" "$BUNDLE_ID" app` when appropriate.
A matching identifier alone doesn't establish the revision. Simulator testing
can use clones; don't assume another booted simulator contains the test data.
Never reset a shared simulator, grant permissions or inspect personal stores.

## Exercise the affected route

- Prefer an existing XCUITest for interaction. Select a unique accessibility
  identifier within its container. Use a bounded wait for the **expected value**;
  `waitForExistence(timeout:)` alone accepts stale content. Check `isHittable`
  for the intended control, exercise the intended sequence and assert its effects.
- In an approved isolated manual run, `xcrun simctl launch "$UDID" "$BUNDLE_ID"`
  requests launch, not readiness. Use the actual navigation under test.
  `simctl openurl` can bypass it. A screenshot can show layout, not accessibility
  or persistence. Capture only synthetic data in approved private locations.
- For an edit expected to update an open list, keep that list alive. Observe the changed row and an
  unaffected neighbor **without** a forced refresh. Separately terminate and
  relaunch the same test app with the same store if authorized. Disable any
  fixture reset between phases. A restored screen could be cached or refetched;
  check an independent reader for a local persistence claim. Never copy a lone
  SQLite main file from a running WAL store as a complete snapshot.

## Check the evidence

Use the [project's result bundle](README.md#reading-results). On supported Xcode
versions `xcrun xcresulttool get test-results tests --path "$RESULT"` identifies
individual cases. Compare names, skips, retries and destinations with the request.
For a divergence, correlate [safe diagnostics](../swift-logging/README.md) with
that run. For timing or memory claims use a comparable device, build and workload
with the project's Instruments or metric procedure; simulator responsiveness
alone is not device performance. Report unavailable hardware or fixtures.
