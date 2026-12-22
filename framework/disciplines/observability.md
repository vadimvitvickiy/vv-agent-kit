# Diagnosing failures during development

**Choose the question before the signal.** When two causes look the same to
users, identify where they diverge. Reuse existing instrumentation first.
Implement the smallest missing observation with the behavior and its tests.
A pure transformation usually needs a focused test, not a new event stream.

For example, if a list depends on publication after a save, inspect the committed record,
then the publication and the active consumer. A correct record with no update
narrows the search; it does not prove which subscriber failed. Prefer a fixture,
explicit result or state inspection if that already distinguishes the causes.
If neither branch is observable, report the gap rather than guessing.

## Follow one operation

- Use structured events at decisions and effects. Record a stable category,
  outcome, duration and safe failure class. Log a failure once where its
  consequence is known, not at every catch and method entry.
- Follow asynchronous handoffs and expensive calls with the project's tracing
  facilities. Preserve context only across trusted boundaries. On a device
  without tracing, correlate a small number of lifecycle events instead.
- Distinguish the logical operation, the attempt and the span. Retries share
  intent but not attempts. A restart can start a new trace. Use approved opaque
  correlation values, not user identifiers or the actual idempotency key.
- Use metrics for rates, latency distributions, errors and saturation. Bound
  labels to known categories; never put unique identifiers in metric labels.

For a timeout, distinguish a failed write from a committed write whose reply
was lost. In an authorized isolated check, exercise both failures. Correlate
attempts without recording payloads or credentials. Inspect the durable
records and reopened queue independently before and after retry. A missing
span may reflect sampling, not an absent write. If the commit cannot be
observed, report an unknown outcome rather than assuming a retry is safe.

## Keep signals useful and safe

- Follow project levels and retention rules. Use trace/debug for detail,
  info for meaningful outcomes, warning for unexpected recovery and error
  for failed operations. A handled retry is not necessarily a failed operation.
- Allowlist fields. Omit whole models, request bodies, raw error text, secrets,
  credentials and personal information. Inspect nested errors and exported
  trace attributes too. Never rely solely on a viewer hiding a field.
- On high-volume paths check cost and sampling. Avoid duplicating an existing
  span in logs. Prefer a bounded summary to a message per item.

## Check the signals while developing

Exercise success and a controlled failure in an authorized environment. Inspect
what is actually collected. Can another engineer locate the first divergence
and follow recovery? For ambiguous failures, vary one cause at a time. Verify
correlation, timing and redaction, using synthetic sensitive markers if useful.
Check the resulting state independently; telemetry alone cannot prove it.

For Swift APIs and privacy annotations, see the Swift logging guide.
