# Verifying changes

**Evidence before assertions.** Check actual outcomes on the relevant revision.
Use only authorized observations and commands. An assessment-only request
ends with results and gaps. Never claim to have run a command you did not run.

## Scope while iterating, sweep at the end

- Run the suites the change can actually reach.
- **Too wide** — a full sweep per small fix — slows the loop someone is watching.
- **Too narrow** — a compile-check when a suite covers the change, or one platform when the edit was
  in shared code — is how a regression ships.
- Compilation establishes buildability only. Without coverage, exercise the
  behavior directly or report the missing observation.
- **A delete or rename reaches every suite that references the symbol**, not just the diff.
- Run mandatory project gates. Sweep the full suite once at the end for
  broad changes or when required. For isolated work check affected paths;
  state what the narrower run leaves out.

## Find a runnable observation

For one consequential path, trace how an engineer could:

1. Select the intended build and isolated destination, establish known state
   and distinguish the test subject from pre-existing data.
2. Enter through the affected caller, perform the action once and observe the
   result at the promised boundary. Identify a completion signal and a bounded
   wait. Note any bypassed steps, substitutes or unavailable permissions.
3. Check downstream effects independently. For a live update, observe the
   already-open consumer **before** refreshing. Reopen separately to check
   recovery; neither observation substitutes for the other.
4. Capture only approved, redacted evidence and restore just the test-owned
   state. If isolation, effects or cleanup are uncertain, stop before mutation.

During assessment map this from existing procedures without running them.
Distinguish a documented route from one actually exercised. If blocked, name
what the nearest available check proves and the smallest missing capability.
Reuse the project's procedure; no new inventory or automation is required.

## Validate the actual outcome

Return to the planned scenario and expected effect. For a critical journey or
changed integration, drive the running product through its real entry point.
Check what the user sees and what survives downstream, including recovery.
For a separately authorized journey check, use the [runtime evaluator](../roles/runtime-evaluator.md).
Name simulated dependencies. A log saying “saved” does not prove a durable
write. After a retry, inspect identities and counts, not only the response.

For performance or capacity claims read [runtime checks](../references/runtime-checks.md).
A correct result can be too slow. A fast error can lower average latency.
Do not require load tests for unrelated work.

## Qualify the evidence

For each consequential claim, match the expected effect to the actual case
and observation. Identify the relevant revision including local edits,
environment and limits. Keep this in the result, not a new project record.

- **Supported:** the observation demonstrates the stated effect under the
  claimed conditions. A fake store can establish caller behavior, not durability.
- **Contradicted:** a relevant observation violates the rule. Show the
  counterexample, distinguishing pre-existing failures from regressions.
- **Unverified:** evidence is missing, indirect, stale or insufficient. Name
  the missing check. A waiver accepts uncertainty; it does not verify a claim.

Preserve conflicting results until explained. A later pass alone does not
cancel a failure. Reassess reused evidence when requirements, code, tests,
data, dependencies or configuration change. Repeat affected checks and all
mandatory gates; keep unrelated valid results.

If actual and expected outcomes differ, use [diagnosis](diagnosis.md).
Report the mismatch. Only with repair authority correct the cause and replay
the original scenario plus affected paths. A local demonstration is not a
production observation.

## Read the result, not the log

- On failure, read the structured result — a result bundle, JUnit XML, a test summary — not
  thousands of console lines. Grepping for `error` reliably finds the wrong ones.
- **Read the count, not just the status.** A typo'd test filter runs zero tests and exits green;
  "0 failures" can mean 0 tests. Check actual passed, failed and skipped cases.
  A total can include skips. Verify the intended cases ran and asserted the rule;
  an unrelated pass is not evidence for a skipped case.
- Incremental builds keyed on source fingerprints can skip a resource-only change entirely.
- When relying on a cached or filtered run, name the gap.

## Passing is not done

- A green suite proves the code does what its tests check, not what was asked.
- Re-read the brief, plan or ticket and check each requirement against the diff. Tests written in the
  same change share the author's reading, so they cannot catch a misreading.

## Before claiming done

- [ ] The result covers the current inputs after the last relevant edit
- [ ] Actual outcomes were inspected; reused evidence is identified as such
- [ ] For tests, the intended cases ran with nonzero passing evidence
- [ ] Required checks ran and each claimed behavior has a matching observation
- [ ] Anything unverified is stated as unverified
