---
name: vvkit-verifying-changes
description: "Use when checking a change, measuring performance, exercising a running system or deciding whether a result justifies a completion claim."
---

# Verifying changes

**Scope:** Answer the requested question. A reference does not authorize edits,
delegation, external actions or integration. Return evidence and limits to the caller.

## Codex runtime

Load referenced skills by reading their SKILL.md. Surveyor, reviewer and runner
skills are role instructions, not registered agent types or enforced tool allowlists.
Delegate only when available and permitted. Inline analysis is not independent
review. Respect session, project and user limits; never override required approvals.
Claude hooks and plugin commands are not active in this package. Existing
`.claude/context/` paths refer to project documents, not Codex configuration.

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

## Validate the actual outcome

Return to the planned scenario and expected effect. For a critical journey or
changed integration, drive the running product through its real entry point.
Check what the user sees and what survives downstream, including recovery.
Name simulated dependencies. A log saying “saved” does not prove a durable
write. After a retry, inspect identities and counts, not only the response.

For performance or capacity claims read runtime checks (`references/runtime-checks.md`).
A correct result can be too slow. A fast error can lower average latency.
Do not require load tests for unrelated work.

## Report honestly

- Separate what passed, what failed (including pre-existing failures) and
  what was not exercised. Name the build, environment and scope that matter.
  A local demonstration is not a production observation.
- If actual and expected outcomes differ, use diagnosis (`$vvkit-debugging-systematically`).
  Report the mismatch. Only with repair authority correct the cause and replay
  the original scenario plus affected paths. When blocked, name the missing evidence.

## Read the result, not the log

- On failure, read the structured result — a result bundle, JUnit XML, a test summary — not
  thousands of console lines. Grepping for `error` reliably finds the wrong ones.
- **Read the count, not just the status.** A typo'd test filter runs zero tests and exits green;
  "0 failures" can mean 0 tests. Check actual passed, failed and skipped cases.
  A total can include skips. Verify the intended cases ran and asserted the rule;
  an unrelated pass or silent reminder is not evidence for a skipped case.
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

<!-- Generated from framework/; edit the source, not this file. -->
