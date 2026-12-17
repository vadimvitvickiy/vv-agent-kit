# Repeatable project editing trial

This small Python project charges postage by started weight block. Its committed
baseline contains a real rounding defect. The worker proposes a replacement
expression and the host edits a file, runs the project tests and keeps a passing
commit on a local branch. Run from the agent-kit root with Git and Python 3.9+.

## Create the baseline once

```sh
lab=.agents/state/parcel-lab
python3 -I -B examples/parcel/create.py "$lab/project"
git -C "$lab/project" status -sb
```

If the project already exists, skip creation. The creator refuses to overwrite
it. Keep the dedicated project on its clean `baseline` branch. Expect four
failures out of seven tests on this revision. The source template here stays
broken intentionally.

## Run a Solo trial

Use the [Solo workflow](../../runtime/README.md#solo-walkthrough) to test
one model without any external inference. From the kit checkout, create an
isolated working copy and confirm the four expected failures.

```sh
trial=$(mktemp -d)
git clone --no-local --branch baseline .agents/state/parcel-lab/project "$trial/project"
(cd "$trial/project" && python3 -B -m unittest checks)
```

Keep the task ledger and documents outside the trial checkout. Start with
`--mode solo` and use the clone's `brief.txt` as criteria. Assess the owner
of weight rounding, record the design and plan, then edit and stage
`pricing.py` in the clone. Inspect the staged diff in a separate self-review
pass. Start a staged review linked to the task, submit and check the report,
and record the decision. After approval, run the checks from the kit root.

```sh
kit local-test REVIEW_ID -- python3 -B "$PWD/scripts/test-unittest.py" -s . -p checks.py
python3 -I -B examples/parcel/oracle.py "$trial/project"
kit resume TASK_ID
kit trace TASK_ID
```

Expect seven passing tests, 15,030 matching oracle cases, a verified task
and no assignment events. Use a fresh clone for each repetition. Retain the
clone while inspecting live evidence. Removing it invalidates that evidence.

## Run one DeepSeek trial

Review [the outbound description](brief.txt) before authorizing its digest.
The worker receives that description and the output format. The test module,
private verification cases and Git history stay local. The command below uses
the signed-in DeepSeek Harness and consumes one inference when the baseline
fails. It requires the Harness client and an active login.

```sh
lab=.agents/state/parcel-lab
python3 -B -m runtime.vvkit --state "$lab/runs.sqlite" edit-project \
  --repo "$lab/project" --source pricing.py --tests checks.py \
  --function extra_blocks --brief examples/parcel/brief.txt \
  --allow-brief-sha256 82a9525ea87c94947bbca4f64a526e162d7c96aac304fd7c35dbff0a1975bfd6 \
  --allow-model deepseek-account/deepseek-flash
```

Use `deepseek/deepseek-flash` instead for the HTTPS adapter with a configured
`DEEPSEEK_API_KEY`. No provider switch is automatic. Record the returned
`run` ID. The reported model is the requested route.

## Inspect without another inference

```sh
lab=.agents/state/parcel-lab
python3 -B -m runtime.vvkit --state "$lab/runs.sqlite" edit-list
python3 -I -B examples/parcel/verify.py "$lab" EDIT_ID
```

Replace `EDIT_ID` with the run ID. The verifier checks the branch parent,
scope and baseline cleanliness, checks out both commits in a temporary clone,
repeats the seven tests, compares 15,030 inputs with an independent quotient
and remainder calculation, and prints the diff. A verified runner receipt
covers the project tests. The larger oracle is an additional acceptance check.

## Reset and repeat

**Repeat the trial command without resetting Git.** Each run starts from the
dedicated project's current committed HEAD in a new temporary clone. The
runner discards that clone after testing, including on rejected edits. Each
successful run adds a distinct local `vvkit/edit-…` branch. The baseline
checkout, its index and uncommitted files stay untouched. There is no push.
Keep branches and the SQLite ledger for comparisons. For a different baseline
create a separate lab and record its revision.

After interruption, use `edit-list` and `resume EDIT_ID` with the same
`--state`. Resume reads the saved receipt. It never repeats a provider call.
If status is `reconcile`, check the worker session before starting another
trial. For `publishing`, compare the recorded branch and commit with Git.
A hard process kill can leave an orphan temporary clone.

## Adapt to another trusted project

Start with a separate local Git repository and a narrowly scoped issue.
Select two tracked top-level Python modules, an integer function with a final
single-line return expression and a standard-library unittest module. Provide
a separate approved brief with the parameter names, constraints and observed
failure. Keep the regression tests and an independent acceptance case local.
Recheck the baseline commit and compare outcomes on identical revisions.

Only integer constants, parameters and basic arithmetic are accepted. The
worker cannot provide shell commands, test changes, file paths or imports.
The host runs trusted Python tests locally under its own permissions.
Temporary clones isolate working files but cannot sandbox arbitrary project
code. Use a disposable machine or container for untrusted projects. Adapt
the independent checker to the new project's behavior before accepting an edit.
