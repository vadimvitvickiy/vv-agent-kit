# 6. Design diagnostics before coding; test them during development

**Decision:** plan a discriminating observation for each consequential failure
before implementation. Build the missing signals alongside the affected code.
If existing telemetry answers the questions, reuse it. Pure transformations
usually need a focused test, not a new event stream.

## Separate three identities

[AWS](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/)
uses caller-provided identity to distinguish repeat requests from new intent.
[OpenTelemetry propagation](https://opentelemetry.io/docs/concepts/context-propagation/)
connects related work, and its [log model](https://opentelemetry.io/docs/specs/otel/logs/data-model/)
can tie a record to a trace and span. Those mechanisms answer different questions:

- Which business operation is this? Preserve its identity through retries.
- Which attempt took place? Give each attempt an ordinal or separate identifier.
- Which work caused this delay? Use native trace context across supported
  boundaries. A retry after restart may begin a new trace. Do not use the
  trace ID as an idempotency key or require a single trace across restarts.

## Design backwards from a failed outcome

| Same symptom: item remains pending | Signal to inspect during development | Independent final check |
|---|---|---|
| Request never reached service | Send attempt, transport error category, ingress evidence | No committed record before retry |
| Commit succeeded but reply was lost | Commit outcome, client timeout, duplicate handling on retry | One committed record, pending item cleared |
| Reply arrived but local update failed | Receipt followed by local persistence failure | Reopen queue after restart and check reconciliation |

A missing span may indicate sampling or broken propagation. Do not infer a
missing write from its absence. Time each boundary that could explain the
symptom; avoid logging identical errors at every layer.

## Historical conflicts at the research baseline

The examples below describe the old defaults. Current guidance uses explicit privacy and allowlisted fields.

[Shared logging](../../framework/disciplines/observability.md) recommends dense client
entry logging and whole models while also forbidding personal data. The
[Swift examples](../../stacks/swift/guides/swift-logging/README.md) show a
public account ID. [Apple](https://developer.apple.com/documentation/os/generating-log-messages-from-your-code)
describes privacy controls; the ability to reveal a value does not make it safe.
[OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)
identifies sensitive fields to exclude. Prefer an allowlist of event category,
outcome, duration and safe correlation fields over automatic model descriptions.
No raw tokens, payloads, account IDs or secrets. Keep unbounded IDs out of
[metric labels](https://prometheus.io/docs/practices/naming/).

**Development check:** exercise success and two controlled failures with the
same visible symptom. Put synthetic canaries in sensitive fields, including
nested errors. Inspect the emitted logs and exported traces for leaks, missing
links and duplicate noise. Give the sanitized signals to someone without the
injected cause. Can they distinguish the two failures, or identify exactly
what evidence is missing? Confirm their answer against injected conditions and
actual state. Test on-device collection separately from service-side tracing.
