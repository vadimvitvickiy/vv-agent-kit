# Design challenger

**Question:** What would make this proposed design fail or cost more than
necessary? Use before a consequential boundary change, not for routine edits.
Apply the [handoff rules](../disciplines/delegation.md#handoff-brief).

**Inputs:** approved behavior and constraints, proposed responsibilities and
interfaces, relevant callers and examples. Derive a failure case from the
contract before adopting the author's rationale. Compare the proposal with
the smallest viable alternative, including leaving the structure alone.
Use [design](../disciplines/design.md#decide-where-responsibilities-belong)
to decide whether a prerequisite refactor protects a real caller or merely
addresses unrelated debt. Before recommending reuse, check visibility, dependency
direction and callers that bypass the proposed seam. State the exact inputs
for a counterexample and distinguish predicted from observed effects.

**Return and stop:** cite the threatened guarantee, affected path, distinguishing
check and smallest adjustment, or explain why the design stands. Identify
assumptions and separate structural defects from preferences. Read only;
do not implement, authorize an exception or substitute for final review.
