# Testing modules and stories

Use this when the contract spans actions, collaborators or lifetimes. Choose
the smallest real assembly that can exhibit the failure. Module and story
are scopes of [composed tests](../disciplines/testing.md#unit-or-component),
not extra suites to create for every change. Use the project's own names.

## Pick the boundary that can fail

- **Module:** if a feature owns the transition from input to state, effect or
  navigation, start at its supported entry. Compose its real decision makers.
  Drive an action; observe the promised state and externally significant effects,
  including what must not happen after cancellation or exit. A mock that emits
  the expected state instead of the module bypasses the decision.
- **Story:** if success depends on a sequence crossing responsibilities, keep
  the participants alive in the required order. Exercise the producer through
  its normal action and observe the consequential result through the real
  consumer. Share the intended data and identity across steps. A separate
  producer test and a reader seeded directly with the answer miss the handoff.
- **System:** use the running product when the claim depends on actual UI,
  deployment, restart or another boundary the assembly omits. Report which
  [observations](../disciplines/verification.md#validate-the-actual-outcome)
  remain missing. An in-process story does not establish a working screen.

For example, to protect a live inbox, subscribe before publishing, establish
its initial contents, publish through the composer, then check the new message
appears once with the right identity and content without reopening. A successful
send callback or a fresh fetch after launch cannot establish live delivery.

## Account for time and effects

Use existing fixtures. Control external input, not intermediate outcomes.
For a virtual timeline, derive both deadlines and delays from the same clock.
Run due work without advancing time; when advancing, visit intervening deadlines
in order, including newly scheduled work. Test the actual boundary rather than
jumping past it. Name any real clock left outside test control.

Observe only contractual events. Check required order and counts, not arbitrary
ordering of independent events. Drain through a known completion or teardown
boundary; fail on unexplained extra effects or pending work owned by the flow.
Account for deliberately long-lived work separately. Dispose subscriptions and
isolate stores, clocks and queues between cases. If the harness cannot observe a
guarantee, report that seam instead of weakening the scenario.
