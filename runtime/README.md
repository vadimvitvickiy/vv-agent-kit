# Portable review pilot

Run from the agent-kit checkout with Python 3.9 or newer. The CLI accepts a built-in
seven-line scheduling example or its corrected control. Any coordinator with local
process access can resume a run by ID. Installed skills continue to work independently.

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
