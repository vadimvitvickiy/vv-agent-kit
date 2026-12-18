---
name: vvkit-writing-logs
description: "Use when planning diagnostics for runtime behavior, adding or reviewing logs, traces or metrics, or investigating indistinguishable failures."
---

# Writing logs

**Scope:** Answer the requested question. A reference does not authorize edits,
delegation, external actions or integration. Return evidence and limits to the caller.

## Codex runtime

Load referenced skills by reading their SKILL.md. Surveyor, reviewer and runner
skills are role instructions, not registered agent types or enforced tool allowlists.
Delegate only when available and permitted. Inline analysis is not independent
review. Respect session, project and user limits; never override required approvals.
Claude hooks and plugin commands are not active in this package. Existing
`.claude/context/` paths refer to project documents, not Codex configuration.

**Choose the question before the signal.** When two causes look the same to
users, identify where they diverge. Reuse existing instrumentation first.
Implement the smallest missing observation with the behavior and its tests.
A pure transformation usually needs a focused test, not a new event stream.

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

For example, a queued send may still be pending after a timeout. A server
commit followed by a client timeout points to a lost reply. A received reply
followed by a local persistence error points to a failed queue update. Check
both the committed records and the reopened queue. A missing span may reflect
sampling, not an absent write.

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

Optional when applicable and available: `$vvkit-swift-swift-logging`.

<!-- Generated from framework/; edit the source, not this file. -->
