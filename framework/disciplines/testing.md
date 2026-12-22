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

- Cover the distinct outcomes, boundaries and failure modes the contract
  requires. Add a case for a guarantee otherwise missed, not to reach a quota.
  Combine cases with the same setup and assertion when that improves clarity.
- Recheck a rule at another boundary only for a distinct failure mode or
  required project gate. Preserve meaningful regression coverage.
- **Always required:** a new type, function or case carrying logic; a changed branch, predicate,
  mapping or constant that alters behavior; a race; persistence; money; **every bug fix**.
- **Not required** — name the test or compiler check that covers it instead: generated and vendored
  code; renames, moves, formatting, comments; pure UI layout (test the view-model mapping); pure
  wiring — a pass-through, a memberwise init, a property restating a `switch`. A new or changed
  hand-off between components is not wiring.
- Genuinely untestable: say so, with the reason. Never skip silently, and never write a dishonest test
  instead.

## Order

- Prefer test first. For a bug, reproduce the reported failure before the fix
  and replay the same inputs afterward. If already fixed, isolate the actual
  implementation difference in an authorized disposable copy. Never stash or
  reset the user's tree or index. Report unavailable comparisons.
- Whenever no pre-fix failure was observed, challenge the test with a
  plausible wrong result, including for changes to existing behavior. Use
  an approved example or independent property. A build error is not a
  behavioral failure. Only mutate authorized disposable copies; if a safe
  comparison is unavailable, state what remains unverified.

## Unit or component

Choose the smallest assembly capable of exposing the defect. A cohesive unit
can span types. When the guarantee depends on a handoff, exercise the actual
participants and boundary it relies on, across processes if necessary. A
substitute can isolate one side but cannot prove the omitted interaction.

- If construction blocks the check, consider a supported [dependency seam](dependencies.md)
  or report the gap. Do not silently narrow the claim.
- For engine-specific behavior, verify against the relevant engine and
  configuration. A repository double can check its caller, not its queries.

## What a test asserts

Name the independent expectation. Comparing a value with itself or calling
production logic again for the expected answer checks nothing. For retries,
check identities and multiplicity: an extra delivery and a lost one can leave
the total unchanged. Distinguish a repeated attempt from a second intent.

- **Use an independent basis for expected behavior.** Approved examples,
  invariants, independent reference implementations and relations between
  inputs and outputs can all discriminate. Check what each would miss: a
  round trip alone can hide matching encoder and decoder mistakes. A value
  copied from a run characterizes behavior; it does not establish intent.
- Avoid change detectors. Assert wording, ordering, counts or intermediate
  results when required, not merely because the implementation produces them.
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
2. **It detects a plausible wrong behavior.** Use the [failure comparison](#order).
   Distinguish simulated mistakes from actual reproduction. Report any gap.
3. **No access widening.** Unreachable through the real seam is a design finding.
4. **No tautology:** a constant; non-nil when the content is the point; your own fixture's contents;
   waiting for X then asserting X; what the previous line proved. **If it would still pass with every
   function returning nothing or empty, it tests nothing.** A negative test fails at the guard it
   names, not an earlier one.
5. It runs in the project suite responsible for the guarantee.
6. Isolate shared resources or explain necessary serialization.
7. Match repetition to uncertainty and mandatory gates. Prefer controlled
   interleavings for races; repeated passes alone cannot exclude them.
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

Name each added check and the defect it detects. Identify existing coverage,
any gaps and the disposition of regression tests.

## Elsewhere

- For pruning, consolidation or substantial replacement of coverage, use
  [test maintenance](test-maintenance.md). For routine assertion changes,
  check that the updated test still detects the relevant failure.

## Sources and attribution

Budget, owner-layer, maintenance and effect-only guidance draws on sergdort's
*Pragmatic Testing* (2026), after Orta Therox's *A Pragmatic Approach to iOS
Testing*. Negative-test and fixture rules and baseline review figures draw on
OpenClaw's `test-audit`.
