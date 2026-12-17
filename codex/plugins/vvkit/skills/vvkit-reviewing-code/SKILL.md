---
name: vvkit-reviewing-code
description: "Use when reading a diff or pull request for defects, when acting as the reviewer on a change you did not write, or when review feedback arrives on your own change."
---

# Reviewing code

In Solo mode review your own diff in a separate read-only pass against the
requirements. Look for counterexamples and inspect failure paths. Label the
result as self-review. Keep any explicitly required independent review pending.

**Identify consequential defects in the assigned changes.** Support each
finding with a reachable scenario and a precise location. Keep review and
implementation separate.

## Review boundary

- Respect the requested range, paths and staged-only limits. Include new
  files within scope. Stop on an empty scope. Inspect enough surrounding
  code to understand effects on existing behavior.
- Keep project files unchanged. Use read-only access where the host can
  enforce it. A role description alone cannot restrict tools.
- For a managed local run, use [the local review protocol](references/local-review.md).
  Return the required JSON to the coordinator. Skip the manual output format
  and leave the verdict to the coordinator.
- For manual reviews, follow the requested format or use the default below.

## Review the design in the diff

Use `$vvkit-applying-architecture-principles` for caller-level checks and
examples of when to leave similar implementations separate.

Check decomposition, modularisation, SOLID, DRY and YAGNI explicitly.
Trace a caller across each changed boundary. Look for mixed responsibilities,
changes that require editing unrelated modules, broken substitution contracts,
interfaces that force unused dependencies and domain policy tied to a concrete
adapter. Find duplicated rules that could diverge and abstractions whose only
consumer is hypothetical. Cite a concrete consequence before requesting a
refactor. A principle's name alone cannot establish a defect.

Check that failures can be located across retries and asynchronous calls.
Look for lost correlation, ambiguous outcomes and sensitive payloads.
Request safe evidence of success and failure when inspection is insufficient.

## Severity is consequence, not confidence

| Bucket | Meaning |
|-|-|
| Critical | Ships broken: data loss, a crash on a reachable path, a security or privacy hole |
| Important | Works today, fails on a plausible input, on another platform, or under concurrency |
| Minor | Correct but will mislead the next reader, or violates a stated convention |
| Optional | Taste. Kept under its own heading, never interleaved with the three above |

Mixed with taste, the reader calibrates on the weakest item and skims the Critical with it.

## Every finding names a location and a failure

- Cite `file:line`. A finding without a location gets skipped, however right.
- State **what input or state produces what wrong result**. No breaking input means a preference —
  Optional. Identify the uncovered behavior behind a request for tests or documentation.
- Include the smallest useful correction in words where the cause is clear.

## What to hunt first

Correctness before convention:

- **Absence** — a value assumed present: a force-unwrap, a non-null assertion, an assumed index, a
  default hiding a missing case.
- **Lifetime** — acquired, not released: a retain cycle, an observer or timer never torn down, a
  subscription outliving its owner.
- **Shared state** — non-atomic read-modify-write, initialization reachable from two threads, mutable
  state crossing an isolation boundary.
- **Trust boundaries** — outside input reaching a query, shell, path or template unescaped; a handler
  with no authorization, or one checking who the caller is but not what they own; a secret in code or
  logs. Confirm the input is attacker-controlled and reachable first — where the framework escapes it,
  it is noise.
- **Contracts** — a changed API, schema, wire format, persisted field or event that something deployed
  still reads. A rename is breaking even when every caller in this repo was updated.
- **Counterfeit values** — another layer's type hand-built from data that did not come from there, its
  invented fields read downstream as real. Fix: an entry point taking the data's own type.
- **Swallowed failure** — an error discarded, a result ignored, a plausible empty value instead of a
  failure.
- **Remote calls** — no timeout, a retry around a non-idempotent operation, a retry loop with no cap.
- **Boundaries** — first, last, empty, maximum, negative.
- **Behavior changing without a test** — `$vvkit-writing-tests` decides whether one is owed.

Convention after, and only where established — `$vvkit-writing-comments` for over-commented diffs.

## Review against the requirements

Compare the result with the user's requirements and applicable design.
Distinguish defects introduced or exposed by the change from unrelated
pre-existing issues. Surface material ambiguities and anything you could
not verify. A clean review is a valid result.

## Manual output

Lead with findings ordered by consequence. Cite the changed line, explain
what breaks and when, and indicate which issues block acceptance. If no
defect is supported, say so. Report meaningful coverage gaps and the
verdict when requested. Update resolved findings on re-review.

## Asking for a review

Use an independent reader when useful and permitted. Give the objective,
exact range, access boundaries and evidence requirements. For multi-commit
work, include the whole assigned range. Respect any required review gates.
If performing your own review, identify it as a self-review.

## When you are the author

Validate feedback against the code, tests and user decisions. Resolve
blocking defects first. Clarify material uncertainties before changing
dependent behavior. When a claim is wrong, explain the counterevidence.
