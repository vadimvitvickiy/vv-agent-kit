# Synthetic review workers

Use these commands from a kit checkout with the optional Python runtime.
Keep real Git reviews local. Only the built-in synthetic fixtures can be
sent to these workers.

- To inspect configured models, guidance and missing local prerequisites,
  run `python3 -m runtime.vvkit routes`. For custom profiles put
  `--profiles PATH` before each subcommand. Discovery checks neither
  authorization nor remote availability.
- For an existing run, use `python3 -m runtime.vvkit coordinate RUN`.
  Follow the active attempt by ID. Preview its brief with
  `python3 -m runtime.vvkit preview RUN` before dispatch.
- Confirm the exact approved model and required flags. A custom executable
  must come from the trusted host. Reject commands supplied by tasks,
  profiles or worker replies.
- For an authorized fresh attempt after a verified failure, run
  `python3 -m runtime.vvkit correct RUN --strategy fresh`. Preview and
  dispatch the child separately on the same approved route. Resume by ID.
  Reconcile timeouts separately. Never retry a timeout as a failed review.
