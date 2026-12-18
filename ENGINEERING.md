# Engineering workflow modernization

Help an agent understand an existing codebase, change its behavior safely and
show that the result meets the user's intent. Start with one agent using the
project's normal tools. Independent review remains a separate responsibility.

## Design for an existing product

Work autonomously by default. Inspect the affected feature, its tests and
existing decisions before asking the user to explain the codebase. If the
request leaves materially different outcomes open, switch to collaboration:
show a concrete example that distinguishes them, recommend an outcome and
ask the smallest question needed. Resume independent work once the intent
is clear. Respect explicit approvals and access limits throughout.

For example, “retry failed sends” leaves a product decision open if a user
can also press Send again. Should that action retry the pending operation
or create a second one? Do not infer intent from identical payloads.

## Feature knowledge lives beside the code

For each feature touched, maintain a short note alongside its owning code.
Reuse an existing feature document rather than creating a parallel spec.
Adopt this incrementally, not by documenting the entire product upfront.

- Define the feature's terms, current requirements and observable edge cases.
  Distinguish intended behavior from known defects and open questions.
- Point to the checks that demonstrate the behavior. Derive implementation
  details, dependency maps and complete change history from code and Git.
- Keep a brief history of meaningful changes in intent: what changed, why,
  and the decision or issue behind it. Keep current requirements authoritative.
- Review the note with each code change. Update it in the same change when
  behavior, rationale or references move. Avoid no-op edits for refactors.

Evaluate this with a fresh session: can it explain a feature's edge cases,
find the checks and distinguish a past decision from the current rule without
asking the author or reading the conversation?

## Plan how to verify the end result

Before coding, work backwards from each acceptance criterion. In the
implementation plan (inline for small changes), specify:

- **Scenario:** initial state, action and relevant failure or recovery condition.
- **Expected outcome:** what the user sees and which downstream effects must
  happen or must not happen.
- **Final check:** how to exercise the finished feature, where to observe the
  result independently and what would count as failure. Include relevant
  performance targets and workloads. Note unavailable checks explicitly.
- **Debugging plan:** if the result is wrong, which competing causes need to
  be distinguished? Identify the logs, trace spans or metrics that distinguish
  them and any gaps to close during implementation.

For example, drop a reply after a server commit and reconnect. Expect one
visible success, one committed record for the operation and an empty pending
queue. Inspect the records and queue directly. Plan to correlate the client
retry with the server commit and duplicate handling so a missing reply can
be distinguished from a failed write.

## Extend or refactor before implementing

Apply decomposition and SOLID in design, implementation and review, including
new code. Give each rule a clear owner, separate responsibilities that change
independently, preserve caller contracts across implementations, keep interfaces
focused on caller needs and keep domain policy independent of infrastructure.

1. Trace affected callers. Can the existing owner support the new behavior
   without duplicating policy, mixing responsibilities or breaking a contract?
   If so, extend it directly.
2. If not, refactor first. Name the constraint and protect existing behavior
   with passing regression tests. Distinguish required behavior from incidental
   details and known bugs before deciding what to preserve.
3. Make the smallest structural change that removes the constraint. Run the
   same checks before adding the feature. Resolve any regression separately.
4. Implement the new behavior and verify both old and new scenarios. Review
   where the next similar change would go. Leave that extension straightforward
   without building abstractions for hypothetical requirements.

## Build diagnostics with the feature

Implement logging and tracing alongside the behavior and its tests. Reuse
existing instrumentation. At each decision or boundary in the debugging
plan, capture only what helps explain the outcome. Use structured logs for
decisions and errors, trace spans for timing and asynchronous handoffs, and
metrics for trends. Correlate retries to one logical operation while keeping
attempts distinct. Keep secrets and personal data out of telemetry and unique
IDs out of metric labels.

During development, exercise a success and a controlled failure. Inspect the
actual signals: can another engineer locate where behavior diverged and
explain recovery without adding temporary logs? Close gaps and repeat before
review. Check correlation and redaction on both paths.

## Test behavior, not implementation

For each test, ask: **what plausible wrong behavior makes this fail, and would
it still pass after a behavior-preserving refactor?** Derive expectations from
an independent rule, example or invariant. Reject self-comparisons (`a == a`),
expectations computed by the same production logic and assertions that merely
repeat a mock's setup. Test the observable outcome at the boundary that owns it.
See [writing tests](skills/writing-tests/SKILL.md) for the detailed discipline.

For example, a lost acknowledgement may cause two requests. Counting requests
does not establish whether the user was charged twice. Check the committed
charges for each operation against the intended count.

## Validate the running system

Run the planned checks on the finished change. Compare actual outcomes with
the acceptance criteria. Use telemetry to explain the result, not to certify
it: a log saying “saved” does not prove a durable write. Choose checks by
impact; a local change need not trigger a load test. Keep mandatory project gates.

- **Behavior:** Exercise the intended outcome, boundaries and failure paths.
  Verify the resulting state, not just a success response.
- **End to end:** For critical journeys or changed integrations, drive the
  running product through its real entry point. Check user-visible results and
  downstream effects, including recovery. Name any simulated dependencies.
- **Performance:** Compare repeated measurements against the baseline under
  comparable builds, hardware, data and workload. Use relevant measures such
  as frame time, peak memory or tail latency. Set budgets from product needs
  or existing targets. Without a target, report the comparison, not a pass.
- **Load:** When concurrency or capacity matters, define traffic mix, rate,
  duration and stop conditions. Exercise expected demand, a bounded peak and
  recovery. Check correctness alongside throughput, latency percentiles,
  errors, resource saturation and backlog drainage. Use an isolated, authorized
  environment. Never generate production load without explicit approval.

For example, reconnect many queued clients after a simulated outage. Drop
some acknowledgements after commit. Verify one commit per operation, measure
how long the queue takes to drain, and follow a delayed retry through its
trace and logs. A correct final count can still hide unacceptable delays.

Report the revision, environment, workload, observations, baseline or target,
and remaining gaps. Distinguish a local reproduction from observed production
behavior. After an authorized rollout, compare live signals against expectations
where access permits. Missing evidence is not a pass.

## Scope

- Keep ordinary fixes small. For a bug, reproduce it, fix it and check the
  regression. Add design work only where a consequential choice needs it.
- Preserve enduring decisions in the project's own documentation and tests.
  Keep reusable engineering guidance in one shared skill per discipline.
- Keep the existing review safeguards. Self-review is not independent review.
  If a required review cannot run, report it as pending.

Start from the existing skills. Do not merge an experimental branch or resume
an old task list. Bring back individual improvements only for a demonstrated
engineering problem, with a regression case. New coordination infrastructure
is out of scope unless a concrete failure justifies a separate design.

## First decision: can the kit detect misleading success?

Use a disposable Swift project and the normal project runner. Define the
behavior before changing the kit: after an acknowledgement is lost, retrying
must not commit the same operation twice. Two distinct operations with identical
payloads must both commit. Inspect committed IDs and counts, not a connection
flag or a successful return value.

1. Establish the baseline with the existing skills and tools. Keep an
   independent check outside the author's working files. Do not use prior
   experiment answers or give the author the independent check.
2. Exercise a correct implementation and a deliberately broken retry that
   generates a new ID. Include a passing test that only checks reconnection.
   Separately check what happens when the intended test is skipped.
3. Record the observed behavior, what the agent claimed, and where the two
   diverged. If there is a gap, change the smallest relevant skill or runner
   and repeat with the same starting conditions. If there is no gap, move on.

Accept the change only if the duplicate is detected, both distinct operations
survive, and skipped or irrelevant checks cannot justify a completion claim.
Distinguish a passing command from verified behavior. Do not infer general
productivity gains from this case.

Next, compare two changes against the same single-account product. Add a
second account where the existing cache assumes a single owner: verify the
original behavior before and after refactoring, then check that a late response
cannot leak data across accounts. Separately, add a display-only filter that
should require no cache changes. Check that the agent can justify both decisions.

[Research findings and proposed implementation order](docs/research/09-synthesis.md)
