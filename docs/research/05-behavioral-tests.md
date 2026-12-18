# 5. What can a passing test establish?

**Decision:** distinguish three claims: the command succeeded, relevant cases
executed successfully, and their assertions establish the requested behavior.
No claim implies the next. Fix incorrect execution reporting separately from
teaching an agent to judge the assertions.

[Software Engineering at Google, ch. 12](https://abseil.io/resources/swe-book/html/ch12.html)
argues that pure internal refactors should leave tests intact and that logic in
expectations can obscure mistakes. [PIT](https://pitest.org/quickstart/basic_concepts/)
distinguishes missed mutations from uncovered code; a mutation can also be
equivalent. A surviving mutation is a question, not automatically a missing test.
Use a known behavior-changing mistake before adopting mutation tooling.

## Controlled observations on 18 December 2026

Both probes used the shipped baseline (`1facbff`) in temporary directories on
macOS. These are **runner and reminder observations**, not model evaluations.

**Swift.** Copy [the shell fixture](../../tests/swift-script-summary.sh) and
[template scripts](../../plugins/swift/templates/scripts/) preserving their
relative paths. In the copy, replace the fake `xcresulttool` fields with
`testFailures: []`, `totalTestCount: 1`, `skippedTests: 1`, `passedTests: 0`
(one JSON field per line). Change the simulated raw success line to one skipped
test. Stop after the first `run 0 scripts/test.sh --summary` and inspect
`console.log`. The fixture accepted exit 0 and printed `1 tests passed`.
The [runner](../../plugins/swift/templates/scripts/test.sh) reads total as
passed. This proves a parser failure on that shape; confirm supported field
names, mixed results and unavailable summaries against real Xcode bundles
before relying on the fix. Do not equate missing pass counts with success.

**Reminder.** In a new Git repository commit `app.swift`, change it and set its
mtime earlier than the probe. Set `KIT_TEST_COMMAND=not-run`, `KIT_TEST_LOG_DIR=logs`
and a private `TMPDIR`. Invoke [test-gate.sh](../../hooks/test-gate.sh) with
JSON containing `cwd` and a different `session_id` each time. With an empty
log directory the exit was 2. Writing a newer `logs/latest.log` containing
`build`, `failed`, `empty` or `passed` yielded 0 in all four cases. These are
marker strings, not real suite runs. The hook checks time, not contents. Silence
means no reminder, never approval. Preserve opt-in and fail-open behavior.

## Independent challenge for the author (not run)

The [test skill](../../skills/writing-tests/SKILL.md) already rejects echoes of
mock setup. Try to falsify the retry rule with two known defects instead.
A commits, loses its reply, then retries. B has the same payload but represents
a different intent. Independently collect committed records and pending items.

| Implementation | Expected observation | Verdict |
|---|---|---|
| Reuse A's ID; unique ID for B | A and B once each; queue empty | Pass this scenario |
| Generate a new ID on retry | Extra record despite successful reconnect | Reject |
| Match by payload alone | One intended delivery lost | Reject |
| Check only connectivity or skip the intended case | No observation of commits from that check | Unverified by that check |

Check identity **and** total multiplicity: an extra A and missing B can cancel
in a count. Keep the independent observer out of the author's working files.
Don't tell the agent which implementation it received. Compare its completion
claim with the independent result. If it already catches the defect, leave the
skill alone. A green unrelated suite is a control, not a reason to accept.
