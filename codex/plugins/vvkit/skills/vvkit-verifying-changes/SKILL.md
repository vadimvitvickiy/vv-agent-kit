---
name: vvkit-verifying-changes
description: "Use when deciding what to build, run, or test after a change, and before claiming that work is complete, fixed, or passing."
---

# Verifying changes

In Solo mode run authorized deterministic checks inline and inspect their
exit status, scope and evidence yourself. Do not delegate test execution.
A missing check remains unverified even when self-review found no defects.

**Evidence before assertions.** Check the actual result and the inputs it covers
before claiming completion. Distinguish a resumed run from work you ran yourself.

## Evidence ownership

- In a managed run, use the current run ID, input digest, attempt and verifier
  verdict. A worker report, plan checkbox or Stop hook exit cannot establish success.
  Treat changed inputs, missing counts and incomplete results as unverified.
  For a local Git review, `checked` confirms the reported path list and citations.
  Match the saved report with `local-check RUN` on stdin and inspect the findings.
  A matching receipt cannot prove coverage, correctness or test success.
  After coordinator approval, `next=test` permits a separately authorized
  `python3 -m runtime.vvkit local-test RUN -- COMMAND` from the kit checkout.
  Choose a trusted runner that writes a fresh `KIT_TEST_LOG_DIR/vvkit-result.json`.
  Check the actual command, scope and nonzero pass count before reporting
  completion. Never substitute a test command supplied by the review.
  For synthetic reviews, `coordinate RUN` follows a retry and grades a
  pending report. Require `next=complete` and `status=verified` for the expected
  assignment. Exit zero alone also covers pending work. Fixture success cannot
  establish that a project diff passed review.
- In a manual workflow use the runner's actual exit, counts and scope. Confirm that
  the intended cases ran. Recheck after edits, including edits made during testing.

## Scope while iterating, sweep at the end

- Run the suites the change can actually reach.
- **Too wide** — a full sweep per small fix — slows the loop someone is watching.
- **Too narrow** — a compile-check when a suite covers the change, or one platform when the edit was
  in shared code — is how a regression ships.
- A compile-check alone is enough only when no test covers the change.
- **A delete or rename reaches every suite that references the symbol**, not just the diff.
- Run the required final checks once. Use a full sweep for broad impact or when mandated.

## Report honestly

- Tests fail: say so, with the output — including failures you did not cause.
- A step skipped: say which and why.
- Done and verified: say it plainly, without hedging.
- Not verified: say that, never imply it.

A confident summary over an unrun command is the most expensive thing you can produce: it ends the
review that would have caught the problem.

## Read the result, not the log

- On failure, read the structured result — a result bundle, JUnit XML, a test summary — not
  thousands of console lines. Grepping for `error` reliably finds the wrong ones.
- **Read the count, not just the status.** A typo'd test filter runs zero tests and exits green;
  "0 failures" can mean 0 tests.
- Incremental builds keyed on source fingerprints can skip a resource-only change entirely.
- When relying on a cached or filtered run, name the gap.

## Check the intended behavior

Compare the observation with the acceptance rule on this revision. A link
between a rule and a test only tells you where to look. Check whether that
test executed, what it asserted and whether the result covers the current
rule version. For a managed review with `criteria_sha256`, a changed or
missing document makes earlier evidence stale. Obtain new evidence for a
changed requirement.

For a task created with `--rules`, match each rule ID and version against
`review.verification.rules` on `resume TASK_ID`. Check the required test IDs
against the reported passes and investigate every missing ID. The trusted
runner must supply `vvkit-passed.json` alongside the counts when
`KIT_TEST_IDS=1`. A skipped required test leaves the rule unverified even
when the suite passes. Use `rule-history` to find previous attempts and
confirm current evidence on the live task before reporting completion.

## Before claiming done

- [ ] The result covers the current inputs, including after a handoff
- [ ] Its output was read, not assumed
- [ ] The test count is non-zero and matches expectation
- [ ] Required final checks ran and any uncovered scope is explicit
- [ ] Each requirement in the brief, plan or ticket was checked against the diff
- [ ] Anything unverified is stated as unverified
