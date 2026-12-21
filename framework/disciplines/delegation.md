# Delegating work

**Keep one writer per workspace.** Stay inline unless delegation is permitted
and independent investigation or isolation of verbose output merits a handoff.
File count alone is not a reason to delegate. No worker inherits extra authority.

For repetitive edits, do one unit by hand, then build a tool and check its
output against that unit before applying it elsewhere.

## Choose one bounded question

The primary engineer owns the design, product questions, integration and
final claims. Keep dependent decisions together. Use a separate reader when
an independent expectation matters or a focused answer can replace a broad
search. Count briefing, validation and duplicated reading, not just the
primary session's savings. If checking the handoff means repeating the whole
investigation, stay inline. Prefer a deterministic command for a known check.

These are independent questions, not a sequence of agents. Without delegation,
apply the relevant discipline inline. Required independent review still needs
a separate qualified reader; otherwise report it pending.

| Question | Give the reader | Return and stop |
|---|---|---|
| [Investigation and impact](exploration.md): where is the guarantee owned and who could break? | Behavior, component, revision and relevant project decisions | Trace the active owner and callers to effects. Cite one useful precedent and its limits, affected checks and any unconfirmed reach. No redesign. |
| [Contract test design](testing.md): what should pass independently of this solution? | Approved examples, public interface, constructible input types and test conventions, initially without the candidate patch | Fix expected observations first. Then inspect fixtures for feasibility. Return distinguishing cases, acceptable alternatives and missing seams; propose test code only if requested. |
| [Edge cases](design.md): which reachable sequence could violate a guarantee? | Supported inputs, lifecycle, constraints and the rule, not a favored solution | Return up to three distinct counterexamples with setup, expected effect and basis. Separate open product choices from defects. None is a valid result. |
| [Execution](verification.md) or [diagnosis](diagnosis.md): what actually happened? | Authorized environment, target, limits and observation sought | Return exact selection, outcome, skips, evidence location and first known divergence or missing signal. Do not repair or retry uncertain effects. |
| [Independent review](review.md): does the evidence support the change? | Approved intent, exact scope and original observations, not the author's verdict | Report material findings and coverage limits. A narrow investigation cannot certify the full change. |

## Handoff brief

1. **Objective** — the question, not the procedure. Over-prescribed steps yield shallow work.
2. **Boundaries** — required project rules, exclusions, allowed actions and
   stopping point. Default to read-only; execution and edits need explicit
   scope. Keep writes serial. No further delegation without permission.
3. **Inputs** — revision including relevant local edits, paths and interfaces.
   Share only authorized material. If the role needs a blind first pass, check
   inherited context and accessible files; disclose if isolation is uncertain.
4. **An output contract** — exact shape and a length cap. A `file:line` or verbatim output behind every
   claim, verified facts apart from inferences.

A fresh context is not independent approval. Never let a contributor certify
its own work. If inputs are missing, return the precise gap rather than guess.

## Accepting a result

A report is a claim about the work, not evidence. It cites locations just as fluently whether or not
it read them.

- **Read the cited `file:line` yourself** for every claim a decision rests on.
  Check that the inputs are still current. Resolve material contradictions by
  direct inspection or reproduction. Carry forward verified decisions and open
  questions, not a transcript. Resume at the original decision.
- Treat a proposed case as a hypothesis. Confirm the input can be built,
  the expected outcome is authoritative and the test fails for the intended
  reason. Do not lose other required coverage to fit the handoff.
- **Verify the same claim as for inline work.** For tests, match the revision,
  suite, target and filters to the request. Require a successful exit, actual
  passes, no failures and execution of each required case. A skipped case,
  empty selection or missing counts cannot establish it. Use the runner's
  evidence or recheck within permission; label unsupported claims unverified.
- Challenge consequential conclusions with independent evidence, not a vote.
  Preserve required approvals. If an independent reviewer is needed but not
  available or authorized, leave review pending rather than self-certifying.

## Common mistakes

| Mistake | Why it fails |
|-|-|
| Fanning out implementers to go faster | Conflicting edits; writes stay serial |
| Delegating the plan | The planner needs the full conversation |
| Accepting an unchecked "done" | It reports what it intended |
| Delegating just because multiple files changed | The same decision may need one context |
| Omitting the output contract | Unstructured results defeat the isolation |
| Passing on a task without approval | Keep ownership with the caller; never assume permission to delegate further |
| Re-reading a result that timed out | It can double-count or truncate. Reconcile any side effects before retrying |
| Reporting an unfinished investigation | You do not know what it found until the evidence arrives |
