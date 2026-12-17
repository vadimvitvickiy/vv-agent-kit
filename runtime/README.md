# Portable development tasks and reviews

Run from the agent-kit checkout with Python 3.9 or newer. A local review
checks evidence against a real Git diff. Synthetic reviews, delivery exercises and bounded project edits use
explicitly selected worker routes. Any coordinator with local access can
continue by run ID and database location.

## Run a repeatable project edit

The [parcel project runbook](../examples/parcel/README.md) creates a persistent
Git baseline and tests a DeepSeek arithmetic repair in a disposable clone.
Use `edit-project` for one authorized attempt, `edit-list` for the recorded
outcomes and `resume EDIT_ID` to inspect a receipt. The original checkout
stays on its starting revision. Review the saved branch before integrating it.

## Resume a development task

Keep a private SQLite ledger outside the project. Any local host with access
to that ledger can recover the same task. The following examples use a
checkout. Substitute the standalone launcher below when needed.

Write a short project document with relevant architecture, constraints and
decisions. Use a separate document for acceptance criteria. Each document
must be nonempty UTF-8 text up to 64 KiB. Keep credentials out of these files
and command arguments. The ledger and task JSON contain the full text.

```sh
kit() { python3 -m runtime.vvkit --state "$HOME/.vvkit/tasks.sqlite" "$@"; }
kit project-save --name inbox --context project.md
# Use the returned project identifier.
kit task-start --project PROJECT_ID --objective "Save drafts" --criteria criteria.md
# Use the returned run identifier. Each host can resume before acting.
kit resume TASK_ID
kit task-record TASK_ID --stage design --file design.md
kit task-record TASK_ID --stage plan --file plan.md
kit coordinate TASK_ID
```

Saving changed project context creates a new snapshot for future tasks.
Existing tasks retain their original context and criteria even after source
files change. Use `kit task-list` to recover IDs in the selected ledger.
The inventory shows objectives and linked review IDs. Resume the intended
run to check its current evidence. Each start creates a
distinct task. Replaying a recorded stage with identical text is safe.
A different document for that stage or a skipped stage is rejected.

To pick up work without the original chat or document paths, use the same
ledger and recover the identifiers first.

```sh
kit project-list --name inbox
kit project-show PROJECT_ID
kit resume TASK_ID
```

Omit `--name` for all saved projects. Snapshots appear in order of first
registration, newest first. Saving identical context again reuses its ID.
The inventory includes task objectives, the last recorded document stage,
open assignment attempts and the recorded review status. It omits document
bodies and worker reports. `project-show` returns the selected context and
its digest even if no task uses it yet.

Check `superseded_rules` for higher versions registered under the same
project name. An older task keeps its pinned rule versions. Its results
cannot establish that the newer requirements passed. The inventory reads
only the ledger, so resume the selected task to check its current Git
snapshot and criteria before acting on a recorded result.

To recover exact bytes for a missing task document, choose a new destination
in a trusted private directory on a filesystem that supports hard links.

```sh
kit task-export TASK_ID --document criteria --output /private/path/recovered.json
```

Choose `context`, `criteria`, `design` or `plan`. Use `criteria` for both
plain and versioned requirements. The command checks stored criteria and
context digests when exporting those documents and returns the byte count
and SHA-256 digest. It refuses existing files, symlinks and missing stages.
Exporting a copy leaves the review bound to the original path. If that path
is missing, establish which requirements are authoritative before restoring
anything. Never replace changed requirements to revive an old verdict.

If a verified task's criteria moved and the original path is absent, confirm
that the same requirements still apply. Start a fresh review with the current
review ID from `resume` and the trusted copy at its new location.

```sh
kit local-start --task TASK_ID --revalidate CURRENT_REVIEW_ID \
  --repo /path/to/project --base ORIGINAL_BASE_COMMIT --criteria /private/path/recovered.json
```

For staged work use `--staged` again. The Git snapshot and criteria bytes
must match exactly. An occupied original path, including a dangling symlink,
blocks relocation. The old receipt remains in `previous_reviews`. The new
attempt needs a fresh report, approval and test run. If interrupted, resume
by task ID before taking another action.

The host owns the work. The runtime records supplied documents and reports
the last recorded stage and next action. At `next=implement` the host can
implement the plan directly or [schedule assignments](#schedule-assignments).
The optional `guide` field names a workflow you can read with `kit guide NAME`.
No worker runs automatically. After implementing, check
that the selected repository and diff correspond to this task. The project
name and context alone cannot prove that association.

```sh
kit local-start --task TASK_ID --repo /path/to/project --base BASE_COMMIT --criteria criteria.md
kit resume TASK_ID
```

For staged work use `--staged` in place of `--base BASE_COMMIT`. Supply the
same criteria bytes and keep that file available for subsequent checks.
One task has one current review. Repeated starts are rejected. After interruption
use `coordinate TASK_ID` and follow the current `next` action. Use `review.run`
for the local review commands below. Resume with a runtime that supports
`local-start --task`. Older launchers cannot see the link.

Only the linked review's live evidence can yield `verified` and `complete`.
A changed snapshot makes that evidence stale.
Review decisions and test execution still require separate authorization.

## Choose an execution mode

For skills-only hosts, start with `orchestrating-work`. The runtime uses
the same responsibilities from `kit guide orchestrating-work --reference roles.json`.
Each role lists its scope, expected output and relevant guides. Use
`kit guide NAME` to read one. The local brief's `role` identifies the work
(e.g. `reviewer`), while `decision.owner` identifies who acts (`self` in Solo).
New schedules freeze known role definitions in `contract`. Custom role names
remain available. The separate `--roles` file selects routes and guidance.

Select the mode once at task creation. Omitting it keeps the original workflow
for existing scripts. Resume by ID to recover the recorded `execution` policy.
The host remains responsible for model selection and for honoring the policy
when using its own tools. The ledger cannot attest the active model or prevent
an unrelated process from launching workers.

| Mode | Who does the work | Guidance default |
|-|-|-|
| `solo` | One active model handles every role inline. The scheduler rejects worker assignments. | `minimal` |
| `collaborative` | The host implements directly or schedules selected authorized assignments. | `native` |
| `orchestrated` | The host schedules assignments and completes their dependencies before review. | `native` |

Use `--guidance native|minimal|guided|structured` independently of mode.
Solo review briefs use the pinned level. In the other modes an explicit
assignment, role or profile level takes precedence over the task default.
No mode grants access or launches a worker on its own.

### Solo walkthrough

```sh
kit task-start --project PROJECT_ID --objective "Save drafts" --criteria criteria.md --mode solo
kit task-assess TASK_ID --file assessment.json
kit task-record TASK_ID --stage design --file design.md
kit task-record TASK_ID --stage plan --file plan.md
kit resume TASK_ID
```

Keep the [architecture assessment](#assess-architecture-and-observability)
and documents concise. At `next=implement`, work directly on the change.
For `next=verify-refactor`, review the refactor commit separately with the
exact regression criteria and run its checks. Bind the verified result with
`kit task-refactor TASK_ID --review REVIEW_ID` before developing the feature.
Use that commit as the feature base.

Run `local-start --task TASK_ID` as usual. Inspect the diff yourself, submit
the self-review report, check it and record a decision. Run authorized
deterministic tests inline with `local-test`. Resume the task to check for
`verified` and `complete`. Preserve any required independent review as a
separate outstanding obligation. A self-review cannot satisfy that requirement.

For manual Solo work without a ledger, tell the host to stay on the active
model and use the relevant guides inline. Keep the same architecture,
observability, regression and verification checks. Skip worker routing.

## Assess architecture and observability

Before recording the design, have the architect inspect callers, existing
extension points, ownership and tests. For a feature, pin the assessment
with `kit task-assess TASK_ID --file assessment.json`. Solo requires this
step. Other modes keep it optional. The decision travels with every assignment brief.

```json
{
  "choice": "refactor-first",
  "boundary": "DraftStore.save and its two callers",
  "rationale": "Autosave would duplicate conflict handling in a third caller. Give the store ownership of that policy.",
  "regression": "Both existing callers preserve a newer draft after a delayed write.",
  "observability": "Correlate save and reload by operation ID. Record revision, outcome, conflict count and elapsed time. Exclude draft contents."
}
```

Choose `extend` when the current boundary fits. Choose `refactor-first` when
the feature would split an invariant across owners, break a caller's contract
or force unrelated clients to depend on a new implementation. Capture current
behavior with a test, schedule the smallest restructuring separately, then
make the feature depend on that step. Use `defer` for unrelated cleanup and
record the risk and trigger for reconsideration. The coordinator owns these
dependencies. New managed schedules pin coding rules for decomposition,
modularisation, SOLID, DRY and YAGNI. Reopening an existing schedule preserves
its original brief.

For a managed `refactor-first` schedule, use one root step with role `refactor`.
All feature steps must depend on it directly or transitively. Commit the
refactor separately. Write the exact UTF-8 bytes of the assessment's
`regression` value to a private file, preserving any final newline. Run an
independent committed review with that criteria file and no `--task`. Inspect
the diff, approve the report and run the relevant regression tests. Confirm
that the check actually covers the named behavior before accepting the report.

```sh
kit task-accept TASK_ID ATTEMPT --digest REPORT_DIGEST --refactor-review REVIEW_ID
```

Acceptance requires live verified evidence and a clean worktree. Subsequent
briefs include the prerequisite review ID and commit. Use that commit as the
feature review base in the same checkout, or stage the feature on that HEAD.
The scheduler cannot infer semantic coverage from a passing count. Manual
work without a schedule retains its existing process.

At review, check actual dependencies, substitutability and behavior against
the assessment. Exercise success and failure, inspect the emitted application
events and verify that safe identifiers survive asynchronous boundaries.
Record any new architectural risk or missing diagnostic evidence before approval.

## Trace a development task

```sh
kit trace TASK_ID
kit troubleshoot ATTEMPT_ID
kit troubleshoot REVIEW_ID
```

All three identifiers select the related timeline. Troubleshooting focuses
on the requested attempt or review. Use sequence numbers for ordering and
UTC timestamps for correlation with application logs. Events commit with
the state changes. Earlier tasks may have a partial history. Check live
status with `resume` before acting on any recorded result.

The investigator follows the relevant operation across boundaries and
identifies the first unexpected outcome. Inspect the runner when the exit
code alone cannot establish a test failure. Reconcile interrupted writes
before retrying. If evidence is insufficient, assign an instrumentation
step, reproduce and collect a new trace. A second role verifies the diagnosis
with a failing regression case and reruns it after repair. One host can
perform both roles. These commands do not launch agents or change verdicts.

The local trace covers development tasks, assignments and linked reviews.
Application instrumentation belongs in the code under development. Use
opaque identifiers and bounded labels. Keep secrets out of step names.
Events share the private ledger's access controls and retention period.

## Exercise an offline repair loop

```sh
kit loop-start --budget 8
kit loop-run LOOP_ID --once
kit resume LOOP_ID
kit loop-run LOOP_ID
```

The fixture runs two asynchronous deliveries with identical private data.
One acknowledgment is lost. The investigator detects missing telemetry,
the instrumentation step enables correlated events, and the next investigation
identifies duplicate commits. The repair enables deduplication by operation.
A separate deterministic check requires one commit per operation, preserved
trace context, distinct spans and an allowlisted event shape.

Each handoff commits one receipt with a parent attempt and a digest over
the previous receipt and current evidence. A restart can replay an unfinished
disposable simulation. Completed steps remain recorded. Exhaustion, repeated
ineffective edits or an inconclusive diagnosis escalate with exit 1. This
exercise only changes in-memory service settings. It has no project writes,
provider calls or permission to launch external workers by default.

To authorize one synthetic repair suggestion, start a new run with at least
eight handoffs and supply `loop-run LOOP_ID --allow-model deepseek-account/deepseek-flash`
for the signed-in DeepSeek Harness or `--allow-model deepseek/deepseek-flash`
for the HTTPS API. Only a fixed synthetic question leaves the host. The
worker can choose between two keys. The service and verifier run locally.
An interrupted dispatch remains at `reconcile` with no automatic retry or
provider switch. Inspect the provider session before starting another run.

## Require named tests for versioned rules

For tasks that need traceability, use `task-start --rules rules.json` in
place of `--criteria criteria.md`. A plain criteria document still works
with a counts-only runner. The rules file is the acceptance document.

```json
[
  {
    "id": "DRAFT-1",
    "version": 2,
    "text": "Restore a saved draft after restarting the editor.",
    "paths": ["src/editor/drafts.py"],
    "tests": ["test_drafts.Drafts.test_restore_after_restart"]
  }
]
```

```sh
kit task-start --project PROJECT_ID --objective "Restore drafts" --rules rules.json
# Record design and plan, then implement the change as above.
kit local-start --task TASK_ID --repo /path/to/project --staged --criteria rules.json
```

Keep the original file available for review and verification. Each nonempty
array contains unique rule IDs. Use letters, digits, dot, underscore or dash
and start with a letter or digit. Each rule needs a positive integer version,
nonempty text and at least one distinct test ID. IDs match exactly, including
case. Within a ledger, the project name identifies the version history across
context snapshots. Increase the version when changing text or the set of tests.
Older tasks retain their pinned requirements and evidence. A new task needs
its own review and checks even if it uses an existing rule version.

When the project identifies implementation files, copy their repository-relative
names into the optional `paths` array. Use forward slashes and exact case.
Each review shows the intersection with its saved Git diff in `changed_paths`.
Renames appear as a deletion and an addition. A path match can represent a
deletion. The runtime treats names literally and never opens files from the
list. Inspect the full diff even if no linked path changed. Moving a file
alone can keep the rule version. Capture the updated links in a new task
because the original acceptance file stays pinned.

Review the assertions and the links. A test name alone cannot establish
what its assertions cover. Follow the normal approval and `local-test`
steps. The bundled unittest helper reports `TestCase.id()` for completed
successes. Keep the discovery root consistent so module names match.
The verifier never executes commands from the document.

For custom runners, when `KIT_TEST_IDS=1` write a JSON array of all passing
test IDs to `KIT_TEST_LOG_DIR/vvkit-passed.json` alongside the normal
receipt. The file must be at most 1 MiB. Each ID must be a distinct printable
string of 1–512 characters without surrounding whitespace. Its array length
must match the passing count. Missing or invalid evidence yields
`unverified`. A successful suite that skipped an expected test also yields
`unverified`. Inspect `review.verification.rules` on task resume for passed
and missing links, then use the rework flow if necessary.

Find all recorded versions of a rule by project name, even if you lost
the original task ID.

```sh
kit rule-history DRAFT-1 --name inbox
kit resume TASK_ID
```

History lists the newest versions first. Within each task, review attempts
appear in execution order. Each entry shows the linked tests and the
recorded evidence for that rule. A null evidence field means the attempt
has no named result for it. History reads only the ledger. A recorded pass
can be stale today, so resume the selected task before relying on it.

### Find linked rules from a diff

When starting from a change, compare its paths to the project's recorded
implementation links.

```sh
kit rule-impact --name inbox --repo /path/to/project --base BASE_COMMIT
```

The `scope` field keeps committed, staged, unstaged and untracked paths
separate. For each rule the latest task that mentions it supplies the
most recently registered mapping. The ledger can include unfinished
tasks. Confirm the project and revision before relying on any link.

- `candidates` lists matching rule IDs, versions, task IDs and test names.
- `historical` shows the last older link for each matching rule and path
  absent from that rule's latest mapping. Check these when files move.
- `unmatched_paths` lists changes without a current link, including changes
  with only historical matches. `rules_without_paths` names rules with no
  implementation links in their latest task.

The command runs no tests. Review the full scope and check indirect callers
and unlinked behavior before selecting a suite.

## Rework a rejected change

Resume the task to recover `review.run` and `recorded_review_status`.
After `changes_requested`, address the findings before starting a fresh
review. The new Git snapshot must differ. A `failed` or `unverified` check
also permits a new review, including when only the report or runner needed
repair. Use the recorded outcome for this decision because editing the
snapshot makes the live review stale.

```sh
kit local-start --task TASK_ID --rework CURRENT_REVIEW_ID \
  --repo /path/to/project --base ORIGINAL_BASE_COMMIT --criteria criteria.md
kit resume TASK_ID
```

Keep the original worktree, comparison base and criteria bytes. For a staged
review, use `--staged` again and keep HEAD unchanged. A new review requires
its own report, decision and test evidence. The task retains earlier receipts
and outcomes in `previous_reviews`. Keep the original reports separately.
If the start reply is lost, resume the task. Reusing the replaced ID fails.

## Schedule assignments

Open existing ledgers with this runtime before continuing on another host.
This installs a SQLite guard that rejects older launchers' attempts to link
reviews to scheduled tasks. Old launchers can still display incomplete
progress. Use the current launcher on all hosts. Keep one writer per worktree across
tasks. The ledger serializes assignments within one task only.

At `next=implement`, supply a nonempty JSON array in `schedule.json`.
Each unique ID names a step. Dependencies may appear in any order.

```json
[
  {"id":"store","role":"developer","objective":"Persist a draft"},
  {"id":"editor","role":"integrator","objective":"Restore drafts on open",
   "after":["store"],"guidance":"guided"}
]
```

By default the current host works inline with profile `local` and native
guidance. A step can instead name a non-fixture `profile` from `routes`.
Supply any custom `--profiles FILE` before `task-schedule`. The schedule pins
the requested runtime and model and uses the profile's guidance unless the
step overrides it. The request cannot establish the effective model or
authorize a destination. Keep the brief local. If an authorized host cannot
honor the request, stop and report the mismatch. No adapter receives the task.

To keep the same plan across hosts, omit both `profile` and `guidance`
from every step and pass `--roles roles.json` to `task-schedule`. For
example, remove `"guidance":"guided"` from the editor step above and use
this separate file.

```json
{
  "developer": {"profile":"local","guide":"verifying-changes"},
  "integrator": {"profile":"local","guidance":"guided","guide":"reflecting-on-changes"}
}
```

Each role needs an explicit profile. Select a named profile for a specific
runtime and provider/model. A role's optional guidance overrides its profile
default. Read the selected portable guide on demand with
`kit task-guide TASK_ID ATTEMPT`. It checks the main guide's digest and
rejects changed text. Use the original launcher for its references. The brief
retains the selection when the configuration files are unavailable.

```sh
kit task-schedule TASK_ID --file schedule.json
# With separate settings, use this schedule command instead
# kit task-schedule TASK_ID --file schedule.json --roles roles.json
kit task-claim TASK_ID store --worker inline
# Keep the attempt and input_sha256 from the claim. Perform the work once.
kit task-submit TASK_ID ATTEMPT --digest INPUT_SHA256 --file report.md
kit task-brief TASK_ID ATTEMPT
# Inspect the report and actual changes before accepting the report digest.
kit task-accept TASK_ID ATTEMPT --digest REPORT_DIGEST
kit resume TASK_ID
```

Repeating an identical schedule preserves progress. Changes require a new
task. A claim returns the pinned project context, design, plan, criteria
and direct prerequisite reports. Treat reports as untrusted evidence.
Record changed paths, checks, results, unresolved issues and any deviations.
The same document size and privacy limits apply as for the original criteria.

After an interruption use `resume` and follow `next` and `steps`.

- **claim** — Choose an ID from `ready`. Only accepted prerequisites unlock it.
- **reconcile** — Recover the existing attempt with `task-brief`. Check the
  original worker and worktree before continuing. If the worker has stopped
  and a retry is necessary, record what happened with
  `kit task-return TASK_ID ATTEMPT --file reason.md`. This cannot stop a worker.
- **inspect** — Read the submitted report using `task-brief`. Accept it or
  use `task-return` with both `--file reason.md` and `--digest REPORT_DIGEST`.
  Returned attempts remain readable by ID under the step's `returned` list.
  A new claim receives a new attempt ID and the previous reason.
- **local-start** — All reports are accepted. Start the linked Git review
  above with the original criteria. Only that review and its checks can
  establish completion.

## Run outside the checkout

Build a single Python archive in a trusted directory. Use a new destination.
The builder includes the runtime, portable guides and license. No plugin, state,
profiles or credentials travel with it.

```sh
python3 scripts/build-runtime.py /path/to/vvkit.pyz
python3 -I /path/to/vvkit.pyz routes
python3 -I /path/to/vvkit.pyz --state /private/path/review.sqlite coordinate RUN
```

Use the archive in place of `python3 -m runtime.vvkit` for every example below.
The default state path is relative to the current directory. Use an absolute
`--state` path to resume from different directories. A local Git assignment
also requires the original worktree at the recorded path. Keep the archive and
database outside that worktree. The host still supplies Git, Python 3.9+,
any selected worker client and the authorized project test command.

## Use guidance without a plugin

```sh
python3 -I /path/to/vvkit.pyz guide
python3 -I /path/to/vvkit.pyz guide applying-architecture-principles
python3 -I /path/to/vvkit.pyz guide reviewing-code
python3 -I /path/to/vvkit.pyz guide reviewing-code --reference local-review.md
python3 -I /path/to/vvkit.pyz guide reflecting-on-changes --reference self-review.md
```

The index contains only names and triggers for design, planning, delegation,
worker selection, review, self-review and verification. Load one body at a time and
request references by their listed filenames. The SHA-256 digest identifies
the exact returned body. Generic host notes replace native plugin settings.
Use the same launcher when following examples written for a checkout.

These are local instructions for a coordinator. They grant no tools or
permissions and are never automatically sent to a model. Reading a guide
does not create a ledger or start a workflow.

## Coordination decisions

`coordinate RUN` returns the next action and a `decision` object for both
local and synthetic work. Read `decision.owner` for the next role. The top-level
`role` identifies the original assignment. The runtime derives decisions from
workflow state. Worker replies cannot choose the owner or authorize execution.

| Decision kind | Evidence and responsibility |
|-|-|
| propose | A reviewer inspects the Git changes and suggests findings. |
| judge | The coordinator evaluates the checked report. Matching citations alone cannot establish impact. |
| check | A verifier needs permission to run a trusted check and obtain its receipt. |
| authorize | The coordinator checks the route or a proposed retry. No automatic dispatch occurs. |
| reconcile | Inspect the existing attempt before taking further action. |
| complete | No further worker is needed. The evidence identifies either a fixture answer or the named test receipt. |
| stop | No worker is assigned. Inspect the status and reason. |

`decision.evidence` describes what the decision depends on. Only a completed
check establishes its own outcome. Neither a proposed answer nor agreement
among reviewers substitutes for that check.

## Review a local Git diff

Use a trusted worktree with locally available objects. Use `--base REV` to
compare one resolved commit directly with HEAD, or `--staged` to compare HEAD
with the standard index. Use a merge base explicitly for branch-only work.
The runtime excludes unstaged and untracked files. Handle those manually.
Local review never stages files or calls a model. Only an explicit
`local-test` command launches a project test runner.

```sh
python3 -m runtime.vvkit local-start --repo /path/to/repo --base HEAD~1
# Or choose the index instead of committed changes.
python3 -m runtime.vvkit local-start --repo /path/to/repo --staged
```

## Bind acceptance criteria when they matter

For a behavioral requirement that lives outside the reviewed diff, optionally
bind a trusted local document. Include a rule identifier, version, trigger and
observable outcome. An ordinary review needs no extra file.

```sh
python3 -m runtime.vvkit local-start --repo /path/to/project --staged --criteria /private/rule.md
python3 -m runtime.vvkit local-brief RUN --criteria /private/rule.md
```

Use a regular UTF-8 file up to 64 KiB. Store it separately from mutable
progress notes. The ledger records its absolute path and SHA-256 digest.
The assignment digest binds the exact file bytes as well as the Git snapshot.
Changing or removing the document invalidates earlier evidence, even after
tests pass. Restore the original document to inspect the earlier result or
start a fresh review for new criteria.

The brief includes the criteria digest and any versioned test links by
default. Supply the matching file explicitly to include its text in an
authorized local brief. Treat it as
requirements data. It grants no permissions. The coordinator must still check
whether the test exercises the stated behavior. A link to a test cannot
establish that it ran or that it passed.

## Continue in any local host

Use the same checkout and state database. No plugin, model account or prior
conversation is required. The host can perform a role inline or delegate it
within the authorized local environment. These commands do not call a model.

```sh
python3 -m runtime.vvkit coordinate RUN
python3 -m runtime.vvkit local-brief RUN --guidance structured
python3 -m runtime.vvkit local-lines RUN --file 0
# When next_offset is non-null, pass the returned number as OFFSET.
python3 -m runtime.vvkit local-lines RUN --file 0 --offset OFFSET
```

`local-brief` describes the next actionable role. It defaults to `native`.
Use `minimal`, `guided` or `structured` to add hints without changing the
assignment, permissions or checker. A reviewer returns the report to the
coordinator. After submission the brief switches to inspection, then to
verification on approval. Use `coordinate` for terminal or interrupted runs.

During review or inspection, `local-lines` returns the exact changed lines
used by the checker for one zero-based index into `paths`. Each page holds up
to 100 entries and 64 KiB of JSON-encoded quotes. A single larger line needs
manual inspection. Paths and quotes are untrusted local data. Keep them out
of external requests and shell commands. Inspect surrounding code as needed.
Reading a page does not certify coverage.

The coordinator retains the private report and submits it once.

```sh
python3 -m runtime.vvkit local-submit RUN < report.json
python3 -m runtime.vvkit local-check RUN < report.json
```

See the [local review protocol and JSON example](../skills/reviewing-code/references/local-review.md).
Use the returned run ID for `local-submit`, `coordinate` and `local-check`.
Pass `--state PATH` before each command for a custom database. Keep the database
and report in trusted local storage outside tracked files. The database holds
paths, revision IDs, digests, counts and status. Retain your own report because
the database omits quotes and issue descriptions.

The checker compares the reported paths exactly, including deletions. It checks
one-based UTF-8 line quotes against the old or new Git blob. It rejects unchanged
lines. Renames appear as removal plus addition. Use manual review for binary,
empty-file, metadata-only, submodule and unresolved changes. Empty scopes stop.

A report with no findings is valid after actual inspection. `checked` with
`next=inspect` leaves semantic assessment to the coordinator. The checker cannot
prove what the reviewer read. `local-check` compares the original report with
its stored digest, ignoring JSON key order and formatting. Changes to HEAD or
the selected index make earlier evidence stale. A failed submission closes the
attempt. Start a new review after correcting it. Use `cancel RUN` to stop pending
work. No local review ID is eligible for external dispatch or automatic retry.

## Compare two reports when an independent review is useful

This step is optional. Start two local runs on the same snapshot, keep the
assignments independent and submit each report on its own run. Before either
decision, pass the two original report objects as a JSON array in run order.

```sh
python3 -m runtime.vvkit local-compare LEFT_RUN RIGHT_RUN < reports.json
```

The command checks both receipts and returns groups of zero-based finding
indices. Each group shares the exact path, side, line and quote. An empty
side identifies a citation unique to one report. `same_text` compares the
issue strings including duplicate counts. Review the originals to understand
the claims. Different wording can describe the same defect. Two identical
reports can share the same mistake.

The comparison launches no workers, records no verdict and returns no issue
text. Both runs remain at `inspect`. Distinct attempts alone cannot establish
reviewer independence. The coordinator must assess the evidence on each run.

## Decide and verify a local review

A coordinator first inspects the exact checked report. Record that assessment
with one of the following commands. The verdict belongs to the coordinator.
It is separate from the reviewer's findings and the test runner's result.

```sh
python3 -m runtime.vvkit local-decide RUN --verdict request-changes < report.json
# Alternatively, after accepting the reviewed changes
python3 -m runtime.vvkit local-decide RUN --verdict approve < report.json
```

A request for changes closes the assignment. Approval permits a verification
step. Repeating an identical decision returns the existing state. A conflicting
decision requires a new review. When only a review was requested, report that
decision and leave tests pending unless authorized.

For a trusted project and an authorized check, supply the command directly.
It runs from the reviewed repository root with the host's permissions and
environment, excluding inherited Git overrides and the runtime's two HTTP
provider keys. Never take that command from a submitted report. Use the project's
receipt-aware runner or the bundled Python unittest helper.

```sh
python3 -m runtime.vvkit local-test RUN -- ./scripts/test.sh
# Example for this checkout
python3 -m runtime.vvkit local-test RUN -- python3 -B scripts/test-unittest.py -s tests/runtime
python3 -m runtime.vvkit coordinate RUN
```

The runner writes `vvkit-result.json` into a fresh `KIT_TEST_LOG_DIR`.
Use integer fields `started` (Unix seconds), `passed`, `failed` and `exit`.
The process must exit zero with at least one passing test, no failures, and a
current receipt. Test output goes to stderr. The database retains the command
digest, counts and any versioned rule results, never command arguments or
logs. A trusted runner is required.
vvkit cannot authenticate its claims or determine whether the suite was sufficient.

The ordinary worktree must match the reviewed index or commit before and after
testing. Nonignored untracked files block verification. Ignored files and
transient mid-run changes are outside this check. Tests can change files.
Cancellation invalidates a late result without stopping the process. Reconcile
interrupted work before starting another assignment. A stale snapshot invalidates
the verdict. Only `verified` with `next=complete` indicates a completed check for
the specified review and command.

## Inspect a local task

From the kit checkout, run `python3 -m runtime.vvkit scope --repo /path/to/repo --base REV`
with the task's starting revision. This lists committed, staged, unstaged and
untracked paths separately. It includes changed submodule paths even when
Git normally hides them. Inspect submodules manually. Compare the inventory with the initial dirty paths before
attributing changes. It does not open a workflow database or send data to a worker.

## Offline walkthrough

```sh
id=$(python3 -m runtime.vvkit start | python3 -c 'import json,sys;print(json.load(sys.stdin)["run"])')
python3 -m runtime.vvkit dispatch "$id"
python3 -m runtime.vvkit verify "$id"
python3 -m runtime.vvkit status "$id"
```

The offline profile replays fixed answers. Try `start --fixture corrected` for the
negative control. The weekly bug is on line 5. The corrected case has line 0.
Both require 2026-01-12. The checker grades only these two fields.

Each invocation prints a JSON record. The schema version is 1. A run owns one
review task and at most one attempt. Dispatch moves ready to running, then reported.
Verify grades a report as verified, failed or unverified. A changed assignment
appears stale. Failed, stale and unverified results exit 1. Command errors exit 2.
Check the status field before claiming success.

State lives in `.agents/state/vvkit.sqlite`. Pass `--state PATH` before the subcommand
to share a different database. Use `cancel RUN` to invalidate a pending attempt
after interruption. Cancellation prevents accepting late results. It cannot recall
an already sent prompt. Reconcile any in-flight work before starting a new run.

## Request one fresh review

When verification rejects a well-formed answer and a retry is authorized, run
`python3 -m runtime.vvkit correct PARENT_ID --strategy fresh`. The command creates
a separate ready run. Its record includes the original run ID in `parent` and the
chosen `strategy`. Preview the returned run ID and dispatch it separately with the
same profiles file and exact external model authorization. Verify the child by ID.

The child receives the same task and guidance without the rejected answer. The
original result stays failed. Repeating the request returns the same child, even
after cancellation. A child cannot request another retry. Resume never launches
work. Stale evidence, invalid dates or line numbers, transport errors and changed
routes block correction. A quota error remains unverified.

## Continue from any host

Give the next coordinator the original run ID and access to the same SQLite file.
Use `python3 -m runtime.vvkit coordinate RUN` from the kit checkout. Supply
`--state PATH` and any `--profiles PATH` before the command. This follows an
explicit child, grades a reported answer once and returns a summary without
the worker message. It never dispatches a worker or launches tests. `resume RUN` still addresses
one exact attempt.

| next | Host action |
|-|-|
| review | Inspect the local Git assignment and submit the private report. |
| inspect | Check the local receipt and assess the findings. |
| test | Run an authorized local check against the approved snapshot. |
| preview | Inspect the returned run ID with `preview`. Dispatch only within the approved scope. |
| reconcile | Work is running. Check the original worker before cancelling. |
| restore_profile | Supply the original profile before continuing. |
| consider_fresh | A failed root qualifies for one explicit fresh attempt. |
| stop | Inspect status. Never silently retry a cancelled, stale or unverified run. |
| complete | Record run, attempt and digest. Confirm whether this covered a fixture or a local check. |

Exit 0 includes pending work. Check `next` before reporting completion. Blocked
and failed states return 1, command errors return 2.

## DeepSeek without OpenCode

The `harness` profile uses an existing DeepSeek Harness sign-in. On macOS it
finds the bundled CLI inside DeepSeek Harness.app. Elsewhere install `dsh` on
PATH. Tested with Harness 0.3.0-rc.2. The temporary headless overlay selects
the account provider, disables bundled tools and API-key fallback, and uses
read-only mode with approvals disabled. Harness manages its own stored login
and may retain sessions. Use a trusted installation and headless profile.
The CLI confirms session completion, not the backend's identity.

```sh
python3 -m runtime.vvkit start --profile harness
# Set id to the returned run ID.
python3 -m runtime.vvkit preview "$id"
python3 -m runtime.vvkit dispatch "$id" --allow-model deepseek-account/deepseek-flash
python3 -m runtime.vvkit coordinate "$id"
```

The separate `deepseek` profile calls the official HTTPS chat API directly.
It requires `DEEPSEEK_API_KEY` in the dispatch environment and explicit
`--allow-model deepseek/deepseek-flash`. It never uses the desktop login.
A missing key leaves the review ready. Both profiles support the synthetic review, the delivery exercise and
the bounded project editor. Neither is an automatic fallback.

## Inspect worker profiles

Run `python3 -m runtime.vvkit routes` or
`python3 -m runtime.vvkit --profiles workers.json routes` before selecting a
synthetic reviewer. The command returns JSON without creating state, running
workers or contacting providers. Each profile lists its model, guidance,
required dispatch flags and missing local prerequisites. An empty
`missing_local` leaves sign-in, model availability, quota and any host-supplied
adapter unchecked. Selecting and authorizing the model stays with the host.

## Connect another model

Use a named Codex profile for another model available through that CLI.
For an existing chat completions service use the `chat` transport. For another
protocol use the executable adapter below. Both handle synthetic fixtures only.

### Chat completions

Set the exact lowercase host and optional port before the first slash in
`workers.json`. Everything after that slash is the service's model ID.

```json
{"lab":{"runtime":"chat","model":"gateway.example/vendor/worker:small","guidance":"structured"}}
```

In the trusted dispatch environment set `VVKIT_CHAT_ORIGIN` to the approved
HTTPS origin without a trailing slash. If needed, supply a bearer token in
`VVKIT_CHAT_API_KEY` for that origin only. Keep both out of worker profiles.
Use a private environment for the dispatch command and clear credentials
before switching services.

```sh
export VVKIT_CHAT_ORIGIN=https://gateway.example
python3 -m runtime.vvkit --profiles workers.json routes
python3 -m runtime.vvkit --profiles workers.json start --profile lab
# Set id to the returned run ID.
python3 -m runtime.vvkit --profiles workers.json preview "$id"
python3 -m runtime.vvkit --profiles workers.json dispatch "$id" \
  --allow-model gateway.example/vendor/worker:small
python3 -m runtime.vvkit --profiles workers.json coordinate "$id"
```

For an unauthenticated local server, use an origin such as
`http://127.0.0.1:8080` with model `127.0.0.1:8080/local-model` and no key.
Only that numeric loopback address with an explicit port permits plain HTTP.

The adapter posts one user message to `/v1/chat/completions`. It expects a
non-streaming response with the exact requested model ID, one completed
assistant message and a JSON answer. It rejects redirects, tool calls and
responses over 1 MiB. A returned model name is the service's assertion.
Authorize any downstream providers separately before using a gateway.

### Executable adapter

For a provider with its own client, set a trusted local profile in `workers.json`.

```json
{"lab":{"runtime":"external","model":"local/team/model:small","guidance":"structured"}}
```

```sh
python3 -m runtime.vvkit --profiles workers.json start --profile lab
# Set id to the returned run ID.
python3 -m runtime.vvkit --profiles workers.json preview "$id"
python3 -m runtime.vvkit --profiles workers.json dispatch "$id" \
  --allow-model local/team/model:small --worker /absolute/path/to/trusted-adapter
python3 -m runtime.vvkit --profiles workers.json coordinate "$id"
```

The host supplies a trusted executable at dispatch. Profiles cannot specify
commands. The process receives no arguments, a temporary working directory,
a separate temporary HOME and a system PATH. This is **not an OS sandbox**.
The adapter runs with the host's privileges. It must handle authentication,
enforce the requested destination, disable tools and avoid sending other data.
Use the same trusted adapter on retry. The executable itself is not pinned.

Read one JSON object from stdin. Send only `prompt` to the requested model.
Write one JSON object to stdout and exit zero within 90 seconds. For external
workers, Codex, OpenCode ACP and DeepSeek Harness, the stdout stream must be valid
UTF-8 within 1 MiB, including any CLI events. The coordinator discards stderr
and rejects oversized replies without accepting a partial answer.

Example shapes with an abbreviated prompt follow.

```json
{"schema":1,"role":"reviewer","model":"local/team/model:small","prompt":"Review ..."}
```

```json
{"schema":1,"model":"local/team/model:small","result":{"line":5,"date":"2026-01-12"}}
```

The model field is the adapter's assertion. Wrong routes, unexpected fields,
duplicate keys and nonzero exits fail closed. The coordinator grades the result.

## Optional OpenCode worker

Requires OpenCode 2 with ACP and an explicitly approved provider. Only the synthetic
assignment goes to the worker. The adapter requests a deny-all tool policy in a
temporary home and workspace. This relies on OpenCode enforcement. It provides no
OS sandbox. Use a trusted binary and environment. No user credentials are copied.
Provider availability, costs and data policies depend on the selected route.

```sh
python3 -m runtime.vvkit start --profile hybrid
# Set id to the new run ID. Dispatch sends the example to OpenCode's DeepSeek route.
python3 -m runtime.vvkit dispatch "$id" --allow-model opencode/deepseek-v4.1-flash-free
python3 -m runtime.vvkit verify "$id"
```

For another model, create a trusted local JSON file like this.

```json
{"lab":{"runtime":"opencode","model":"provider/model"}}
```

Pass `--profiles PATH` before both start and dispatch. Select `start --profile lab`
and supply the exact model with `--allow-model` on dispatch. The session must
confirm both model and review mode. Missing routes, changed profiles and unexpected
tool requests stop execution. The worker must return plain JSON within 90 seconds.
There is no automatic retry or fallback.

Run the offline suite with `python3 -m unittest discover -s tests/runtime`.

## Configure guidance per reviewer route

Use named profiles to give the same task different amounts of help. The built-in
profiles default to `native`, which preserves the original prompt. Neither provider
names nor model names determine guidance.

```json
{
  "independent": {"runtime":"codex","model":"openai/gpt-6-sol","guidance":"minimal"},
  "stepwise": {"runtime":"opencode","model":"opencode/deepseek-v4.1-flash-free","guidance":"structured"}
}
```

- `native` sends only the assignment and output contract.
- `minimal` adds one constraint to check.
- `guided` calls out likely mistakes.
- `structured` gives ordered steps, a unit conversion example and output checks.

Supply the same `--profiles PATH` at start, preview and dispatch. Use
`python3 -m runtime.vvkit --profiles PATH preview "$id"` to inspect the exact
ready prompt without starting a worker. The assignment digest includes the brief.
Changing guidance or destination requires a new run. Every level uses the same
checker and exact model authorization. This pilot has one role, reviewer.

## Switch worker or coordinator

Start a fresh run with `start --profile codex` and dispatch it with
`--allow-model openai/gpt-6-sol`. The Codex CLI uses the local login in a temporary
working directory with ephemeral, read-only execution. It ignores user configuration,
disables shell tools, apps, plugins, hooks, multi-agent delegation and web search,
and requests a schema-constrained answer. The adapter checks the completed JSONL
turn and rejects tool events. The selected model is a request to the CLI. Its event
stream does not independently attest which backend served it.

Custom profiles also accept `{"lab":{"runtime":"codex","model":"openai/gpt-6-sol"}}`.
Select the worker before starting. Changing an existing run's route is rejected.

Pass the run ID and database location to a new coordinator. It can call
`python3 -m runtime.vvkit resume "$id"` to verify a reported answer or return
the current state. Resume never dispatches a worker. A provider rate limit
leaves the run unverified. When available, the result includes HTTP 429 and
the suggested retry delay in milliseconds. A new attempt requires a new run.

The synthetic pilot tests worker transport and a fixed answer key. It does not load
or certify review skills. Before integrating a skill, inspect the full body,
references, overrides and generated variants. Test its actual behavior against
the workflow's expected inputs, permissions, outputs and failure cases.
