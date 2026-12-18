# 9. Implementation sequence and decision gates

**Answer:** implement one demonstrated gap per reviewable change, not one
new skill per research paper. Keep [the charter](../../ENGINEERING.md) as the
product goal. These findings are design input, not runtime instructions.

Research snapshot: 18 December 2026, `9a0ad6d` (shipped baseline `1facbff`).
The sources linked in each chapter were consulted for the specific claims
there. Design guidance is distinct from controlled studies. Only the two
local probes in chapter 5 measured kit behavior; the agent trials, application
scenarios and workload comparisons are proposed, not completed.

## Reading order

1. [Current kit and host audit](01-kit-audit.md)
2. [Understanding existing products](02-product-comprehension.md)
3. [Living requirements and history](03-living-requirements.md)
4. [Architecture and preparatory refactoring](04-architecture-refactoring.md)
5. [Behavioral tests and false success](05-behavioral-tests.md)
6. [Diagnostics during development](06-development-diagnostics.md)
7. [Running-system validation and repair](07-runtime-validation.md)
8. [Agent effectiveness and cost](08-agent-evaluation.md)

## Implementation order

Each row is a decision, not a commitment to add machinery. Use the existing
host and project tools. Keep test probes outside shipped skill instructions.

| Step | Evidence and scope | Stop condition before moving on |
|---|---|---|
| 1. Establish the baseline | Run the chapter 5 retry challenge with current guidance first. Confirm the skipped case on real supported Swift summaries. | Record the agent claim separately from actual commits, queue state and runner output. If a grader accepts either known defect, repair the grader first. |
| 2. Fix Swift counting | Reproduce in `tests/swift-script-summary.sh` before touching `plugins/swift/templates/scripts/test.sh`. | All-skipped and zero runs cannot claim success; mixed runs report only passes; genuine passes, failures and missing-summary handling have controls. Document existing-project migration. |
| 3. Clarify reminder semantics | Test `hooks/test-gate.sh` separately. Choose between an explicitly weak activity hint and evidence of a passing run. Review legacy projects and Go/Swift producers first. | No misleading success claim. Keep opt-in, malformed-input fail-open and one reminder per session. Do not introduce a ledger. |
| 4. Align autonomy | Compare clear, ambiguous and approval-held cases against `designing-changes`, `planning-changes` and its execution reference. Resolve conflicting instructions at their source. | Questions track consequential choices. No unauthorized launch or lost independent review. Inspect both native and generated paths. |
| 5. Separate facts from intent | Exercise chapter 2 against `exploring-a-codebase`, then chapter 3 against `capturing-decisions`. | Keep valid requirements despite a bug; a fresh session finds the current rule and historical reason without a second spec. |
| 6. Teach the structural decision | Try both chapter 4 changes using the surveyor and existing design/review skills. | Preserve callers before changing boundaries and avoid redesign for the filter. Add guidance only where the baseline fails. |
| 7. Plan final checks and diagnostics | Connect planning to existing testing and logging skills. Check shared and Swift privacy examples separately. | Independent result check specified before coding, no mock echoes or sensitive canaries, and both controlled failures distinguishable before review. |
| 8. Validate the running product | Exercise chapter 7 with `verifying-changes` and `debugging-systematically`; use stack references for actual commands. | Functional, performance and recovery outcomes reported separately. An unrun check remains explicit. Small fixes stay small. |
| 9. Evaluate the assembled workflow | Replay held-out changes using chapter 8, including a fresh-session follow-up. | Report regressions, overhead and unknowns. Keep only changes that earn their cost. Independent review before integration. |

For each increment: freeze a counterexample and a clean control, observe the
baseline, make the smallest correction, repeat, then run the repository's
[development loop](../../CLAUDE.md#development-loop). Keep unrelated work
out. If evidence already meets the goal, record that and skip the change.
No custom scheduler, provider integration, test database or automatic
benchmark launches are prerequisites.
