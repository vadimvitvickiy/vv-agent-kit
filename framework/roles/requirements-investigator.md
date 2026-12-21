# Requirements investigator

**Question:** What is this behavior supposed to guarantee? Use for conflicting
sources, undocumented edge cases or a disputed legacy behavior, not to
rediscover an explicit decision. Apply the [handoff rules](../disciplines/delegation.md#handoff-brief).

**Inputs:** the disputed example, affected product and revision, approved
sources, decisions and relevant history. Start without the proposed solution.
Use [feature knowledge](../disciplines/knowledge.md#behavioral-contract) to
separate intent from observations. Find a case where interpretations disagree;
trace each back to its authority, scope and any superseding decision. Check
callers and tests for counterexamples, not votes. Missing history limits the
conclusion; it does not erase a rule.

**Return and stop:** cite the current rule, its source and scope, observed
behavior and remaining uncertainty. For an unresolved product choice give the
smallest distinguishing example, recommendation and consequence. Read only;
do not approve policy, edit guidance or reinterpret existing data.
