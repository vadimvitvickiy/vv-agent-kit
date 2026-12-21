# Writing tests

**A behavior change ships with a test that fails when the change is undone — and with no test that
cannot name the bug it catches.** A passing suite establishes only what its
assertions exercised. Tests that restate the code make refactoring harder.

**Read-only review:** apply the criteria to the diff and existing evidence.
Report any gap. The following execution and editing steps are for authorized
implementation only, never instructions to mutate a review target.

## Select the applicable checks

Before choosing cases, combine the relevant checks. Preserve the scope of
planning, implementation or read-only review.

- For Swift tests follow [Swift testing](../../stacks/swift/guides/swift-testing/README.md)
  and the applicable [platform checks](../../stacks/swift/README.md).
- For a feature lifecycle or an outcome across steps, exercise the real
  [module or story](../references/testing-flows.md) at the boundary that can fail.
- For asynchronous completion, cancellation or competing access apply
  [asynchronous and concurrency testing](concurrency-testing.md). Changed state
  reachable from multiple execution domains needs concurrency coverage, even
  without async syntax. This is independent of test scope.

## Before writing a test

Derive the expected observation from the approved rule, examples or defect
report before inspecting a proposed solution when possible. If the patch is
already visible, reconstruct the expectation independently. An unspecified
outcome is a question, not a new assertion. If knowing the proposed fix would
bias a consequential expectation, an authorized [test author](../roles/contract-test-author.md)
can derive cases first. To challenge a narrow happy path instead, ask for a
[reachable counterexample](../roles/edge-case-analyst.md). Either question can
be handled inline. Answer all three:

1. **Which bug does it catch?** A plausible one-line mistake a refactor or wrong fix could introduce —
   not "someone deletes the function". A bug, not a decision.
2. **What ships broken if it is deleted?** If another test or the compiler would fail, it is redundant.
3. **What other correct implementation must pass?** For example, a search
   can cancel older requests or ignore stale results. Check the displayed
   results after out-of-order completion, not whether cancellation was called,
   unless cancellation itself is required.

When a setting selects behavior, distinguish using it from applying the default
or keeping the existing state. Use complementary cases if one input cannot
separate both mistakes. Check that the input actually reaches the decision
and that the expected outcome follows from the contract. A mutation with no
observable effect is not evidence of a missing test.

## How many

- **One to three per behavior change.** Give the reason before a fourth. No cap for concurrency and
  ordering, persistence and recovery, money and access gating — each interleaving that matters is a
  behavior.
- **One owner per rule.** Test it once, at the lowest layer that owns it. Add higher-level checks
  for distinct handoff, sequence, transport or lifecycle guarantees, not to
  repeat lower-level cases.
- **Tests differing in one input are one parameterized test.**
- **Always required:** a new type, function or case carrying logic; a changed branch, predicate,
  mapping or constant that alters behavior; a race; persistence; money; **every bug fix**.
- **Not required** — name the test or compiler check that covers it instead: generated and vendored
  code; renames, moves, formatting, comments; pure UI layout (test the view-model mapping); pure
  wiring — a pass-through, a memberwise init, a property restating a `switch`. A new or changed
  hand-off between components is not wiring.
- Genuinely untestable: say so, with the reason. Never skip silently, and never write a dishonest test
  instead.

## Order

- **Test first** whenever you can; watch it fail for the expected reason — the behavior missing, not a
  typo or import error. A test written after passes on its first run, which proves nothing.
- For a bug, reproduce the relevant failure before the fix and replay the
  same case afterward. If the fix already exists, keep the same inputs. In a
  disposable copy compare the actual unfixed implementation with the fix,
  isolating only the implementation change. Confirm the test runs and fails
  for the reported reason before it passes. A build error is not reproduction.
  Never stash or reset the user's tree or index for this. Without safe
  isolation, report the missing comparison rather than claiming reproduction.
- For new behavior without an old API, use an approved example and challenge
  the check with a controlled wrong result. A missing symbol is not a failing
  behavior. Deliberate mutations belong only in authorized disposable copies.

## Unit or component

If either side alone would pass with the defect, exercise the handoff.
A unit test suffices only when the behavior lives in one type. When the behavior *is* the
collaboration, ship a **component test**: real collaborators in-process, faked only at the outer
edges — network, clock, presentation. That covers a new component that drives others, a substantial
hand-off change (new call, ordering, gate or teardown), and a bug that needs two real collaborators.

- **Faking a middle collaborator** is a unit test wearing a component test's name.
- **A missing seam is no reason to drop to unit.** Move construction to the caller —
  [dependencies](dependencies.md) — or say the seam is out of scope.
- **The database is not an edge to fake with another engine.** SQLite accepts what Postgres rejects.
  Run the real engine, or fake the repository interface and test its queries on the real engine.

## What a test asserts

Name the independent expectation. Comparing a value with itself or calling
production logic again for the expected answer checks nothing. For retries,
check identities and multiplicity: an extra delivery and a lost one can leave
the total unchanged. Distinguish a repeated attempt from a second intent.

- **Expected values are literals from the product rule**, with inputs on the rule's boundary. An
  expectation computed by the code under test, its helpers, or branching on the test's parameters
  passes whatever the code does. A literal copied from running the code is a characterization test —
  say so. A locale- or OS-formatted literal tests the formatter; assert your input to it.
- **No change detectors** — a constant's value, exact wording, private structure, every intermediate
  emission, a grep over source. Test what depends on the decision: not that the retry limit is 5, but
  that the sixth attempt never happens.
- **Your contract, not the framework's.** The route you register, the query you emit.
- **Fixtures preserve the relevant constraints of real data.** Never seed the
  effect the code under test should produce.

## Doubles

- **Do not assert the fixture's own answer.** A mock returning X and a test
  checking only X can pass without the component. A spy can record an effect
  required of the component; verify what actually reached the boundary.
- **Verify effects, not reads** — writes, deletes, purchases, network mutations, analytics,
  navigation, and "never called" for an irreversible one after a failure. A call count on a read
  catches nothing, unless the test is about caching, single-flight or debounce.
- **A double controls scheduling, not semantics.** A fake with its own retry or eviction rule tests
  the fake.
- **Fake at the right level.** A fake that swallows a write the code later reads passes while
  production breaks.
- **Specific where it matters** — arguments, counts, order when they are the contract. An unstubbed
  real network or disk call fails loudly.
- **Extend the shared double before writing another**; a test-local one names the control the shared
  one lacks.
- Fake setup outgrowing the test: switch to a component test.

## The acceptance filter

Every test clears all ten.

1. It compiles and passes.
2. **It fails when the code is wrong.** Use the observed pre-fix failure. If
   there was none, challenge a plausible wrong behavior in an authorized
   disposable copy, especially for timing, callbacks and polling. Distinguish
   a simulated mistake from reproducing the original bug. Report any gap.
3. **No access widening.** Unreachable through the real seam is a design finding.
4. **No tautology:** a constant; non-nil when the content is the point; your own fixture's contents;
   waiting for X then asserting X; what the previous line proved. **If it would still pass with every
   function returning nothing or empty, it tests nothing.** A negative test fails at the guard it
   names, not an earlier one.
5. It lives in the target, module or package that owns the code.
6. It runs in parallel, or is marked serial with the shared resource named.
7. It stays green across three consecutive runs.
8. **No sleep or bumped timeout over a race.** Wait for the condition, or propose an injected clock or
   scheduler. A timing test states why its interval is what it is.
9. **Never weaken an assertion, delete a test or mark a known issue to get green.**
   For a mistaken check, cite the controlling rule and preserve valid coverage.
   Changing the rule itself requires authority.
10. **No production hook** that exists only for the test.

Before finishing, mutate the code in your head — a wrong constant, the other branch, a missing side
effect, an empty return, no check for empty, zero, nil, unauthorized or malformed input. A realistic
mutation no test fails marks unprotected behavior. Use available mutation
or coverage tools within authorization; coverage alone cannot show that an
assertion detects the defect.

## Report

For each test added: its name and the bug it catches. Beyond three, the reason. For each behavior left
untested: the test or check that covers it. For a bug fix: kept, folded or discarded.

## Elsewhere

- For pruning, consolidation or substantial replacement of coverage, use
  [test maintenance](test-maintenance.md). For routine assertion changes,
  check that the updated test still detects the relevant failure.

## Sources and attribution

Budget, owner-layer, maintenance and effect-only guidance draws on sergdort's
*Pragmatic Testing* (2026), after Orta Therox's *A Pragmatic Approach to iOS
Testing*. Negative-test and fixture rules and baseline review figures draw on
OpenClaw's `test-audit`.
