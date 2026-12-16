# Portable review pilot

Run from the agent-kit checkout with Python 3.9 or newer. The CLI accepts a built-in
seven-line scheduling example or its corrected control. Any coordinator with local
process access can resume a run by ID. Installed skills continue to work independently.

## Inspect a local task

From the kit checkout, run `python3 -m runtime.vvkit scope --repo /path/to/repo --base REV`
with the task's starting revision. This lists committed, staged, unstaged and
untracked paths separately. Compare them with the initial dirty paths before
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

This pilot tests worker transport and a fixed answer key. It does not load
or certify review skills. Before integrating a skill, inspect the full body,
references, overrides and generated variants. Test its actual behavior against
the workflow's expected inputs, permissions, outputs and failure cases.
