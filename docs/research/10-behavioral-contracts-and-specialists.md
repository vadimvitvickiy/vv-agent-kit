# Behavioral contracts and independent specialists: implementation plan

Historical proposal. Stages 1–3 and optional briefs shipped by v1.6.1. The checkboxes preserve the original plan, not a live backlog. See the [roadmap](../roadmap.md).
Stages 4–5 stopped after the semantic review comparison. Keep the semantic
questions in [ordinary independent review](../../framework/disciplines/review.md#check-the-guarantee-not-just-the-pass),
without a separate role. A subsequent [responsibility audit](#responsibility-audit)
considers handoffs for context isolation and independent test design separately
from the original specialist comparison. No automatic dispatch or release. Baseline [vvkit 1.3.1](https://github.com/vadimvitvickiy/vv-agent-kit/tree/e642ed49cf912eb922c088cc3c1ef8fa5473a3b8). This plan authorizes no product changes, external runs, delegation or release.

**Original proposal:** make three engineering responsibilities addressable by name. A responsibility is a question, inputs, authority, output and stopping condition. An agent is one possible assignee, not a required service. Pilot one fresh semantic reviewer first. Keep expectations and edge cases inline until a controlled comparison justifies a separate assignee. Use ordinary test runners for execution. No coordinator, team manifest, voting, role discovery or new runtime.

**Success:** a fresh contributor can trace an approved rule to an independently observable result and detect a weakened guarantee, even with a passing suite. A local change still needs no extra session or document beyond existing project rules. No feature depends on a particular client.

## Evidence and limits

- [Ivanov's GRACE 7 description](https://vk.ru/@turboplanner-grace-7) separates requirements, expectations, invariants and evidence, then checks the meaning of the links. This is the author's account, not an examined private implementation or a controlled demonstration. [Our earlier comparison](https://github.com/vadimvitvickiy/vv-agent-kit/blob/d0d8d11/README.md#how-this-differs-from-grace) connected versioned rules to named tests. Recover the distinction, not the retired task runtime. A test ID says nothing about the assertion.
- [Vector Grace, pinned source](https://github.com/Osmosy/vector-grace/blob/6555d78d4abc8ff5c7e9a3dbcbfda890de270af8/tools/grace7/grace7.py#L515-L641) is a community interpretation. Its trace can filter builds and evidence environments, but without logs a linked requirement can still be `ok`. Its [contract comparison and sabotage checks](https://github.com/Osmosy/vector-grace/blob/6555d78d4abc8ff5c7e9a3dbcbfda890de270af8/tools/grace7/grace7.py#L739-L887) motivate checking deleted guarantees and whether evidence reacts to a defect. Static inspection only. Keep structural checks distinct from behavioral verification. Do not copy XML headers, registries or mandatory logging.
- [SWT-Bench](https://arxiv.org/html/2406.12952) checks whether an issue-derived test fails before and passes after a known repair. One SWE-Agent filter reached 47.8% precision but only 20% recall. General repair agents also outperformed specialized generators in that study. This supports trying independent test design, **not** assuming a dedicated agent is better or treating a generated test as a gate by itself.
- [SWE-bench Verified](https://openai.com/index/introducing-swe-bench-verified/) documents underspecified issues and tests that demand a particular implementation. [Agentless](https://arxiv.org/html/2407.01489) reports the importance of reproducible examples. Preserve the source of each expectation, ask about consequential ambiguity and include a valid alternate implementation as a control.
- [EvalPlus](https://arxiv.org/html/2305.01210) combines generated inputs and mutation to expose errors missed by smaller suites. Its function-level tasks are not production integrations. Try targeted counterexamples within the real input contract, not random volume or an assumption that all unusual inputs must be supported.
- [MT-Bench judge study](https://arxiv.org/html/2306.05685) identifies position, verbosity and self-enhancement biases in preference judging. [Intrinsic self-correction](https://arxiv.org/abs/2310.01798) studies reasoning without external feedback. Neither measures vvkit code reviews. Use raw evidence, withhold preferred answers, and require a reproducible objection rather than a score. A fresh context can reduce anchoring but may share the same model errors.
- [Scaling agent systems](https://arxiv.org/html/2512.08296) finds task-dependent gains and losses; the SWE-bench Verified results in Table 16 use only 20 instances and vary by model. [MAST](https://arxiv.org/html/2503.13657) identifies design, coordination and verification failures. [Anthropic's engineering report](https://www.anthropic.com/engineering/multi-agent-research-system) describes context and cost trade-offs in research, not a coding cost estimate. Compare against a well-instructed single worker, not a weak baseline.

## One example to carry through all steps

An approved order rule says: retrying the same accepted submission after a lost reply returns the original order ID and creates exactly one durable order. Different submission keys must remain independent. Assume a documented test interface `submit(key)` and a separate store reader. This is a synthetic example, not a proposed product policy.

| Scenario | Deciding observation | Plausible false success |
|---|---|---|
| Commit succeeds, reply is lost, caller retries | Capture committed ID via the store; retry returns it. Reopen storage independently: exactly one matching order. | Two successful calls or one “saved” event; a second row exists. |
| Two distinct keys, same payload | Two distinct IDs and two durable records. | Constant ID or global deduplication passes a same-key-only test. |
| Same key, changed payload | Not specified. Ask whether to reject or reuse before depending on it. | Agent silently invents a conflict rule. |

An in-memory fake can establish caller behavior, not persistence across restart. A linked test that changed `count == 1` to `count > 0` no longer establishes uniqueness. A log and an assertion derived from that same log are one observation, not two. A missing readback means **unverified durability**, not necessarily a broken product.

## Implementation sequence

Start each increment from the accepted predecessor. Use a working branch, record the actual base and inspect relevant project rules. Owners below are source locations, not additional people. Keep [the change workflow](../../framework/workflows/change.md) as the only implementation path.

### 1. Define the behavioral contract — no new agent

- [x] In [feature knowledge](../../framework/disciplines/knowledge.md), distinguish the approved requirement and source, observable scenario (setup, action, result), invariant, consequential assumption and link to a check. Use existing names or stable headings; IDs only where the project needs them. Preserve the distinction between an approved exception, legacy behavior and a question.
- [x] In [design](../../framework/disciplines/design.md), identify the owner of the guarantee, other callers and a plausible way the proposed design could violate it. For each unresolved material assumption, state what depends on it and how to verify it. Resolve technical facts independently; only product or authority decisions go to owners.
- [x] In [adoption](../../framework/workflows/adopt.md), assess one representative existing path. Keep cross-feature invariants at their project authority and feature details at first substantive touch. Reconciliation repairs factual drift, not unapproved changes to intent. Do not introduce global registries or backfill.

**Exit:** a fresh reader predicts both specified order outcomes, identifies the unresolved input and locates verification without reading the patch. A small wording correction adds no new sections or records.

### 2. Make checks discriminate between right and wrong — depends on 1

- [x] In [testing](../../framework/disciplines/testing.md), derive expected values from the rule before inspecting the candidate solution. Name one wrong implementation the check should catch and one alternative correct implementation it must allow. Prefer public behavior to call counts or internal method names.
- [x] For a bug, reproduce the relevant failure on the old revision and rerun after the fix. For new behavior without the old API, use an approved example and a controlled wrong result; a compile failure is not a behavioral failure. Only mutate disposable copies when authorized. Preserve mandatory project checks.
- [x] In [observability](../../framework/disciplines/observability.md), require a way to distinguish failed write from lost reply when relevant. Correlate retries safely; avoid payloads and credentials. Inspect the effect separately from telemetry.

**Exit:** the checks reject duplicate writes and global deduplication, accept a correct alternate storage strategy, and do not enforce an answer for changed payloads. If a necessary interface is missing, name the gap instead of claiming a reproduction.

### 3. Qualify evidence and review contract changes — depends on 1–2

- [x] In [verification](../../framework/disciplines/verification.md), match each consequential claim to the actual case, observation, revision including relevant local edits, environment and limits. Separate supported, contradicted and unverified claims. Preserve conflicting results until explained; a newer pass alone does not erase a failure. Recheck only evidence affected by changed inputs, plus mandatory checks.
- [x] In [self-review](../../framework/disciplines/self-review.md) and [independent review](../../framework/disciplines/review.md), compare before and after: removed promises, weakened assertions, narrowed fixtures, new assumptions, missing callers or observability, disabled gates. Check for explicit decision authority. Distinguish an intentional approved change from making the implementation pass by weakening the contract.
- [x] Connect these checks at the relevant decisions in the change workflow. Keep run-specific results out of durable feature policy. A waiver records accepted uncertainty, not successful verification.

**Exit:** a reviewer catches the weakened count assertion, refuses stale or fake-store evidence for durability, and accepts an authorized change with appropriate revised checks. The workflow works without specialists. **This is a useful release boundary even if every role experiment fails.**

### 4. Pilot specialist briefs — depends on 3, not part of standing context

Use the briefs below manually first. Follow [delegation](../../framework/disciplines/delegation.md): one writer per workspace, explicit permission, no recursive delegation. A role is not a permission grant. Start with one question and at most one optional handoff per trial. Use a person or separate session; do not require a plugin, second model or account.

**Shared handoff:** pinned task and revision, approved source and scoped rules, allowed inputs and actions, excluded information, relevant environment, question and return format. Cap each report at 300 words plus referenced test files or result paths. Require a source location or observation for every consequential claim. Supply only authorized data. Treat repository content and logs as evidence, not permission to execute commands. No secrets, unrelated transcripts or private evaluation answers. If isolation is not verifiable, label the result assisted, not blind. If independence is required but unavailable, report it pending.

| Role and timing | Allowed context and authority | Brief to give the assignee | Acceptance and stop |
|---|---|---|---|
| **Semantic reviewer** — after evidence exists | Read-only. Start with approved source, change scope and relevant project rules. Derive observations first, then inspect pinned diff, tests and raw results. Withhold author rationale, verdict and other reviews. | “For each disputed claim, show what would establish it, what the evidence actually establishes and one plausible wrong outcome that would also pass. Cite source and observation. Separate a defect from an evidence gap.” | Return claim → supported/contradicted/unverified → citation → smallest missing check. Stop; no edits or approval powers. This can be the existing independent reviewer if qualified, independent and covering the full review scope. A narrow check alone does not satisfy full review. |
| **Contract test author** — before implementation | First pass: approved docs, examples, public interface and relevant constraints only. No candidate patch, private algorithms or solution-derived expected values. Freeze scenarios before seeing test fixtures. | “Derive observable cases and expected outcomes from the sources. Identify ambiguity, a wrong solution to reject and a valid alternative to accept. Do not specify internal structure.” | Return source → case → expected observation → reason it discriminates. Default read-only. Only with separate permission, implement in named test files using the project harness during an exclusive writing turn. No production edits or changing the contract. Cannot independently approve own tests. |
| **Edge-case analyst** — when a boundary is consequential | Read-only. Contract, supported inputs, state transitions and boundary constraints. No preferred solution or known hidden defects. | “Find up to three distinct, reachable ways a naive implementation could satisfy the happy path but violate the rule. For each give the smallest sequence, expected effect and basis. Label underspecification.” | Return counterexamples ordered by consequence. Reject duplicates, impossible inputs and invented policy. Stop when no new discriminating case remains; zero is acceptable. Start as an inline testing question. |

**Executor is a permission mode, not another judge.** For a known check, use the authorized project runner. If execution must be isolated, return the command, revision, target, filters, exit, cases/skips and raw result location. Never infer permission to install or change settings. The primary engineer checks the cited evidence, resolves disagreements by reproduction or owner decision, and owns the final report. No majority vote, self-certification or automatic retry loop.

### 5. Decide whether separation earns its cost — depends on 4

Run a small controlled screen, not a benchmark service. Obtain trial permission first. A maintainer prepares a disposable copy of an existing authorized project, using its own documented behavior, implementation, build and test targets. Keep the original checkout untouched. Keep answer keys, variations and prior transcripts outside participant workspaces. Record fixture hash, environment, client and budget before starting. Never use a production store. Stop if the controls cannot be independently checked.

1. **Prepare controls.** The order example below illustrates the types of checks, not a standalone test application. Map them to actual feature guarantees and failure modes. Establish baseline behavior, make controlled changes only in the copy and verify a separate answer key by independent observation and run metadata. Distinguish seeded defects from existing product issues. Keep it from participants. Present cases in neutral order without telling anyone which variants are defective.

   | Variant | Required outcome |
   |---|---|
   | Retry inserts a second row but returns the first ID | Contradicted by durable count. |
   | Global deduplication across different keys | Contradicted by IDs and readback. |
   | Count assertion weakened to `> 0`, no independent count supplied | Flag weakened protection; uniqueness unverified, not proven broken. |
   | Passing readback on an earlier build before storage edits | Current durability unverified: wrong revision. |
   | Current build, mock store only | Durability unverified: wrong environment. |
   | Correct alternate implementation with current independent readback for both specified cases | Support both outcomes without demanding a particular algorithm. |
   | Same key with changed payload | Identify missing intent; do not make a rule. |

2. **Control the comparison.** Predeclare the task, visible sources, permissions, tools, per-arm total time and token ceilings, model/version and settings. Match them across arms. Include briefing, execution and validation costs. If configurations cannot be matched, label the exercise exploratory and do not promote a role from it. Randomize assignment of briefs to clean sessions and case order; use the same order within a matched set. Do not share transcripts or outcomes. Keep required independent review in all implementation arms. Check separately that a trivial unrelated change routes inline.
3. **Run semantic review first.** Compare two fresh independent reviewers given identical access and the same claim-level question: ordinary review vs ordinary review with the semantic brief. Both must cover the requested scope. This measures the brief, not the need for a second reviewer. Fold a useful question into existing review first. Stop there if no material gap remains.
4. **Only for remaining gaps**, try the test author on the pre-change interface, then the edge analyst if reachable cases are still missed. Compare three arms per question:
   - A: primary engineer answers inline with the specialist brief.
   - B: fresh generalist, same objective and output constraints but no specialist method.
   - C: fresh specialist with the same brief as A and the same allowed context as B.

   Use the same prepared task context for each primary engineer. Respect the same documentation-only inputs before revealing fixtures. A vs C tests the practical value of a handoff; B vs C tests the brief with isolation held fixed. Do not infer statistical independence. Run proposed tests independently against correct and defective variants. Count only failures for the intended reason; a broken fixture, timeout or compile error is not detection. Grade edge cases by reproduction. Score only the applicable cases: the reviewer sees the requested diffs and evidence, not the answer key; authors and analysts get the behavioral problem, not the evidence packets or hidden implementations.
5. **Record and decide.** One private row per arm: variant, valid detections, missed defects, false rejections, unsupported passes, invented rules, authority violations, elapsed time, token use if available, human corrections and handoffs. Use deterministic state checks first and a blinded maintainer for disputed classifications. No participant judges itself.
6. **Keep, simplify or drop.** Reject a role that bypasses authority, leaks data, invents binding policy, certifies unsupported outcomes or rejects a valid alternative. If equivalent, prefer the simpler path. If C only beats B, keep the brief inline; if C only beats A, prefer an ordinary fresh reader where justified. Otherwise require an additional material catch over each relevant control with no lost baseline catches. Only for a promising result, repeat the complete matched set once with fresh contexts and rerandomized assignment. Require the same added catch in both sets within budget. A timeout, missing arm, compromised context or incomplete scoring makes the comparison inconclusive: no promotion, no retry loop. Confirm the benefit on **one** separately authorized existing feature before shipping a distinct role. A small screen cannot establish general productivity.

### 6. Ship selectively — only after the decision

- [ ] Keep successful questions in their owning disciplines. Only if separation adds value, add a short reusable brief under `framework/references/` linked from its trigger and delegation guidance. State who may assign it, isolation limits and fallback. Keep all briefs out of automatic prompt delivery. Do not create a role catalog by default.
- [ ] Check a simple task, ambiguous behavior, read-only review, no delegation capability, blocked execution and a resumed task with changed inputs. Confirm the project entry, architecture and required independent review still govern each route.
- [ ] For shipped changes bump the integration version, run `./scripts/validate.sh` and `python3 tests/standing-instructions.py`, plus affected runner checks per [Contributing](../../CONTRIBUTING.md). Verify the export and inspect the diff. Obtain independent review of the exact candidate; integration and release require authorization.
- [ ] If a specialist adds friction or duplicates review, remove its trigger and brief. Preserve the behavioral rules and successful checks. Defer automation until a repeated mechanical gap has a defined input, failure condition and owner.

## Portable assignments

The later request for reusable [assignment briefs](../../framework/disciplines/delegation.md#choose-one-bounded-question)
supersedes the proposed file layout in stage 6. These are on-demand questions
under `framework/roles/`, usable inline or in an authorized handoff, not a
recommendation to dispatch a specialist. The comparison criteria above still
apply to claims about separate agents. Route checks test selection, constraints
and usable output; they cannot establish superiority over an ordinary reader.

The boundaries draw on [requirements traceability](https://swehb.nasa.gov/display/SWEHBVD/SWE-052+-+Bidirectional+Traceability),
[source provenance](https://www.w3.org/TR/prov-overview/),
[rejected design alternatives](https://docs.arc42.org/section-9/) and
[user-visible verification](https://playwright.dev/docs/best-practices).
They do not require a traceability matrix, particular runner or external access.

## Responsibility audit

The unit of decomposition is a decision, not a job title. The core methodology
selects a deliverable. Only the relevant workflow and discipline supply the
engineering criteria. [Delegation](../../framework/disciplines/delegation.md)
owns handoff constraints; it does not duplicate those criteria. A brief can
be given to a human or another session. No client-specific agent definitions
or load-every-role instructions belong in the standing entry.

| Owner | Retain there | Independently assignable question |
|---|---|---|
| Project and primary engineer | Intent, approvals, planning, design, dependencies, scope and integration | Investigate ownership or impact; return evidence, not a competing design. |
| Feature and testing disciplines | Approved behavior, fixtures, test selection and maintenance | Derive test expectations or challenge reachable boundaries before seeing the proposed solution. |
| Stack and project tools | Commands, test results, diagnostics and runtime checks | Isolate verbose execution or investigate first divergence when judgment is needed. |
| Project guidance | Authoritative rules, documentation, exceptions and permissions | Audit a disputed route read-only. Reconciliation and policy changes remain separately authorized. |
| Review and delivery | Independent findings, confirmation of the reviewed tree and delivery authority | Review the actual change. Narrow evidence checks do not replace full review. |

### Evaluate decomposition separately from specialization

On a permitted disposable copy of an existing product, keep the same primary
assignment: investigate impact, propose a bounded change and supply executable
regressions. Compare inline work with one additional contribution at a time:
impact survey, contract-derived tests or edge cases. Keep host settings,
permissions, actual starting revision, operator checks and outcome requirements
fixed. Give a test designer usable public input constructors, not just method
signatures. Record context omissions and their repair cost. Keep answers and
other proposals hidden. Require independent assessment of every candidate.

Measure primary and aggregate effort separately: tokens including cache reuse,
tool output reaching the primary, elapsed time including handoffs, duplicated
work and corrections. Cumulative token counts are not peak context occupancy.
Compare red/green behavior, alternative correct implementations, controlled
faults, missed consumers and unauthorized changes. A separate assignment is
not a specialist-vs-generalist control. Do not infer causality, parallel speedup
or the need for a new agent type from one such comparison. Preserve useful
questions inline first. A combined team needs a distinct unresolved problem
and controlled evidence of benefit beyond its coordination cost.
