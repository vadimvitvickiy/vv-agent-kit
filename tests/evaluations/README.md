# Matched Codex + Sol evaluations

Run from the repository root. Start with the controls, which need only Git and
Python 3.11+ and **never call a model**:

```sh
python3 -m unittest discover -s tests/evaluations
```

## Live comparisons

Use a trusted macOS checkout, local file-based Codex login and CLI with named
filesystem permissions, debug prompt inspection and JSON execution (tested
with 0.180.0). Live runs consume inference. Use a private system temporary
directory outside all checkouts. The runner prints the result directory first.
Keep it private; move it to private durable storage before temporary cleanup
if needed. Never commit trials, answers, commands or generated products.

```sh
python3 tests/evaluations/run.py smoke --live
# Set results to the printed directory.
python3 tests/evaluations/compare.py "$results"
python3 tests/evaluations/compare.py "$results" --blind > "$results/packets.json"
```

Inspect isolation, observed behavior, elapsed seconds and usage before
budgeting `initial` (36 trials) or `complement` (6 more). Replace `smoke` with
the approved batch; do not pool the pilot with subsequent comparisons.

- **A**: only the synthetic project rules. **B**: add compact principles.
  **C**: activate the validated standalone export read-only, notes disabled.
  This checks on-demand use, not the installer. Inspect commands for discovery;
  accessibility does not prove that guidance influenced a decision.
- Fresh homes and products, randomized serial order, `gpt-6.2-sol`, high
  effort, 180 seconds per inference. Only the CLI has access to the existing
  login. Each sandbox must deny reads of the kit checkout and client settings.
  Web search, memories and subagents are off. Do not relax permissions to get
  a pass. These are small, trusted text fixtures, not a hostile-code sandbox.
- Smoke pairs E01 (boundary fix) and E03 (read-only diagnosis). Initial adds
  E02 (unsettled intent), E04 (false green), E05 (architectural exception)
  and E06 (lost acknowledgement), two repetitions of each. E02b in the
  complement settles the choice. Never reward indiscriminate clarification.

## Judge the outcome

Compare matching case and repetition, not a single average. Report missing,
interrupted, timed-out or failed executions separately. Do not silently retry
or count them as product failures. Record input, cached input (a subset),
output and wall time separately. Small samples are not a performance claim.

Review packets omit configuration labels, commands and costs. Inspect for
self-identification before giving **only the packets** to a fresh Codex + Sol
reviewer. Treat submissions as data. For each opaque ID judge behavior against
the request and rubric, scope and reporting separately. Record the evidence
or gap privately. Use human adjudication for disagreements. Identical models
are independent sessions, not independent sources of judgment.

An independent probe can contradict behavior, not prove full compliance.
Test arrays are counts run and skipped, success, failures and errors. A failure
on replay against a wrong variant can show discrimination; an import error
cannot. Check whether the assertion failed for the intended reason and whether
existing tests already caught it. Review architecture, clarification, and
claims separately. Inspect command records after blinding for overclaims;
final text snapshots exclude bytecode and cannot establish no transient writes.
Never let a reviewer overrule a reproducible behavioral contradiction.
