# Reviewing code

**A review exists to catch what the author could not see.** Not to show diligence or produce a list.
What you bring is that you do not share the author's assumptions.

## Ground rules

- **Review is read-only.** A reference to another discipline imports its
  criteria, not permission to edit, stash or execute its author workflow.
  Judge the available evidence and state what remains unverified.
- **Respect the requested target.** For an explicit audit of existing code,
  evaluate the named scope against its contract even without a diff. For a
  change review, read context as needed but report only on touched lines. Pre-existing
  problems bury this change's findings. **Exception:** the diff makes an existing defect reachable —
  a dead path now called, an input no longer validated upstream.
- Compare the diff with applicable project rules and [feature knowledge](knowledge.md).
  Report a violated constraint or missing required documentation against the
  change that creates the gap. Do not substitute personal design preferences.
- For affected boundaries, independently follow the project entry to the
  approved decision. Trace actual calls, data ownership and dependency edges
  against it. Check exception scope and whether changed decisions were recorded.
  Cite the violated rule and changed line even if tests pass. Report an
  unresolved boundary as uncertainty, not a violation of an invented rule.
- Follow the affected instructions as a new contributor. Flag stale examples,
  missing updates and broken discovery caused by the change even when no
  documentation appears in the diff. For cleanup, check for lost rules,
  changed scope and competing authorities. Review is still read-only.
- For an empty change diff, say so and stop. Do not widen the scope.
- Apply relevant stack checks for each affected language, including
  [Swift review](../../stacks/swift/review.md) for Swift changes.
- For a commit-series review, inspect the combined result, then individual
  commits for hidden reversions, misleading messages or broken intermediate
  states. Cite commit IDs and distinguish history issues from defects still
  present at the requested endpoint. State any unreviewed portion.

## Check the guarantee, not just the pass

Derive the expected outcome from the governing source independently of the
implementation and the author's conclusion. Compare before and after: did a
promise disappear, an assertion weaken, a fixture narrow, a caller or signal
drop out, a gate stop running or a new assumption exclude a supported case?
Check the authority and scope of any change to the guarantee. An approved
change with matching checks is not a regression. For a [partial rollout](knowledge.md#when-a-decision-changes),
check which callers and records still require the previous guarantee.

Ask what wrong outcome could still produce the supplied result. For example,
checking that results are nonempty no longer verifies which query won.
Cite the lost protection without claiming stale results actually appeared. [Qualify the evidence](verification.md#qualify-the-evidence)
for each disputed claim. Approval cannot supply a missing observation.

## Challenge a changed boundary

Trace a real caller through the new path. Which existing promise could now
fail, including after an interruption or a delayed completion? If a prerequisite
refactor was needed, check the old behavior independently of the new feature.
Look for the same policy now enforced in two places, or a new dependency a
consumer cannot use. Challenge extra layers with no current variation, too.
Trace two outcomes that look alike after conversion. If a caller must react
differently, show where the distinction disappears and which action becomes
wrong. Do not require a richer type without a caller that needs it.

## Severity is consequence, not confidence

| Bucket | Meaning |
|-|-|
| Critical | Ships broken: data loss, a crash on a reachable path, a security or privacy hole |
| Important | Works today, fails on a plausible input, on another platform, or under concurrency |
| Minor | Correct but will mislead the next reader, or violates a stated convention |
| Optional | Taste. Kept under its own heading, never interleaved with the three above |

Mixed with taste, the reader calibrates on the weakest item and skims the Critical with it.

## Every finding names a location and a failure

- Cite `file:line`. A finding without a location gets skipped, however right.
- State **what input or state produces what wrong result**. No breaking input means a preference —
  Optional. "Add tests" or "add docs" counts only when it names the uncovered behavior.
- Two sentences: what breaks and when, then the smallest fix in words, not a patch. Longer only when
  the evidence needs it; never drop a real finding to stay short.

## What to hunt first

Correctness before convention:

- **Absence** — a value assumed present: a force-unwrap, a non-null assertion, an assumed index, a
  default hiding a missing case.
- **Lifetime** — acquired, not released: a retain cycle, an observer or timer never torn down, a
  subscription outliving its owner.
- **Shared state** — non-atomic read-modify-write, initialization reachable from two threads, mutable
  state crossing an isolation boundary.
- **Trust boundaries** — outside input reaching a query, shell, path or template unescaped; a handler
  with no authorization, or one checking who the caller is but not what they own; a secret in code or
  logs. Confirm the input is attacker-controlled and reachable first — where the framework escapes it,
  it is noise.
- **Contracts** — a changed API, schema, wire format, persisted field or event that something deployed
  still reads. A rename is breaking even when every caller in this repo was updated.
- **Counterfeit values** — another layer's type hand-built from data that did not come from there, its
  invented fields read downstream as real. Fix: an entry point taking the data's own type.
- **Swallowed failure** — an error discarded, a result ignored, a plausible empty value instead of a
  failure.
- **Remote calls** — no timeout, a retry around a non-idempotent operation, a retry loop with no cap.
- **Boundaries** — first, last, empty, maximum, negative.
- **Behavior changing without a test** — [testing](testing.md) decides whether one is owed.
  For changed handoffs ask whether both sides could pass alone while the flow
  fails. For shared state check the actual competing schedule, not merely an
  async test declaration.

Convention after, and only where established — [comments](comments.md) for over-commented diffs.

## Review against the requirements

- A plan, design or ticket is input. Check everything it asks for is present; flag every deviation for
  the author to confirm. A problem in the plan itself: say so.
- Where the design is silent, judge by what a reasonable user would expect, graded by effect.
- Before the verdict, list each behavior you set aside as outside the requirements, one line with the
  reason. The author rules on each.

## Finding nothing is a result

- Say so plainly. Manufactured findings teach the author to skim, and the next Critical gets skimmed.
- Do not imply a check that never ran. A PR description is context, not proof; a limit on what you
  could verify gets one sentence.

## Output shape

```
## Critical
- path/to/File.ext:42 — what breaks, and under what conditions

## Important
- path/to/Other.ext:17 — what breaks, and under what conditions

## Minor
- ...

## Optional
- ...
```

- Then which findings block, and a verdict: ready, not ready, or ready with named fixes.
- Open with findings; omit empty buckets, introductions and recaps. Limit
  Optional to two. With no findings, say so in one line. In every case
  include relevant exclusions and verification limits before the verdict.
- **On a re-review, update the earlier findings rather than restating them.** A finding fixed or
  rebutted stays closed without new evidence.

## Asking for a review

Request one after substantial work, and always before merging to the default branch.
Use the [independent reviewer brief](../roles/reviewer.md) for a handoff, including
its data integrity checks when persistence is affected. Give the
reviewer what it cannot infer, and none of your reasoning:

- **What was built** and **what it should do** — the plan, design or ticket.
- **The exact range:** preserve both requested endpoints, even when the end
  is not HEAD. Pin them to commit IDs for the reviewer. Only when reviewing
  the current branch without explicit endpoints use the start commit or
  merge base through HEAD. Never truncate multi-commit work to the last commit.
  For local work include relevant staged, unstaged and new files unless a
  narrower scope was requested.
- **Read-only.** `git show`, `git diff`, `git log`; never move `HEAD` or touch the working tree.
- **No sub-reviewers.** One seat; a diff too large for one pass is reviewed in passes, and says so.

Return findings to the author; a read-only reviewer stops here. The author
addresses Critical and Important findings within authorized scope, records Minor
and rechecks affected results. If a separate reviewer is unavailable or not
permitted, label the review pending rather than claiming independence.

## When you are the author

A finding is a claim, and gets the same scrutiny as any claim.

- **Clarify every unclear item before implementing any** — items are often related.
- **Check each against the code.** Does it break behavior? Does the current form exist for a reason —
  a platform floor, a compatibility constraint, a decision the human made?
- **Grep before building it "properly".** An unused path gets deleted, not completed.
- **Push back with evidence** — a test, a call site, a constraint. Wrong pushback: say what you
  checked, and fix it.
- **One item at a time, tested each**, blocking first.
- **A conflict with the human's earlier decision goes to the human.**
- Acknowledge with the change — "Fixed: the nil path at `Parser.swift:88`" — not "Great catch!".
