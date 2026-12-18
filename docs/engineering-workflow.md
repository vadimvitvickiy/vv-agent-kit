# How vvkit connects engineering disciplines

Proposed design · 18 December 2026 · [Charter](../ENGINEERING.md) · [Research](research/09-synthesis.md)

**Carry the user's intended outcome through the work. Choose the next discipline
by the first unresolved question that affects that outcome. Stop at the requested
deliverable.** This is a decision guide for an agent, not a program that dispatches agents.

## What the workflow owns

The missing layer is the connection between decisions. A skill tells an agent
how to investigate a failure. The workflow tells it when a failure invalidates
a design, which behavior to protect during repair, and what to recheck afterward.

| Owner | Decides | Does not decide |
|---|---|---|
| User and project | Intended product behavior, constraints, permissions and required approvals | Which generic checklist every project must adopt |
| Shared workflow | Where to enter, what information to carry, when to reconsider or stop | How to run a particular tool or how many agents to launch |
| Discipline | How to make one engineering judgment well | Whether the task may expand beyond the request |
| Stack and host | Applicable commands, capabilities and delivery of the guidance | What a successful product outcome means |

Use the request and current project evidence first. Answer technical unknowns by
investigating. When two plausible product outcomes remain, show the smallest
example where they differ, recommend one and ask about that choice. Continue
independent work within scope. An explicit approval hold or access limit wins.
Permission to design is not permission to implement, publish or delegate.

## Pick an entry and an exit

| Requested work | Begin with | Stop when |
|---|---|---|
| Explanation or feasibility | Trace the disputed behavior or constraint | Answer with evidence and uncertainty. No product edits. |
| Review only | Compare the assigned diff with intended behavior and affected callers | Report supported findings, unverified scope and requested verdict. No fixes. |
| Design only | Establish intent, constraints, alternatives and final checks | Present the recommended design and unresolved choices. No implementation. |
| Bug fix | Reproduce the discrepancy and isolate its cause | Original failure is resolved and nearby required behavior still holds. |
| Feature or changed behavior | Contrast current and desired outcomes; name what must stay true | New and preserved scenarios are checked on the finished change. |
| Refactor | Identify the structural obstacle and characterize the public contract | Structure improves while behavior stays unchanged. No speculative feature. |
| Performance change | Establish a comparable workload, baseline and bottleneck | Report the measured difference, correctness and resource trade-offs. |

Resume is not a new task type. Recover the requested outcome, inspect the actual
diff and last relevant result, and continue at the first unsupported decision.
Do not repeat completed work or rerun an uncertain side effect without checking
what already happened. A changed requirement invalidates its old acceptance
check; a moved file alone need not invalidate the requirement.

## Carry decisions, not a checklist

For each meaningful change, keep one short thread of reasoning in the existing
brief, plan or conversation: **what changes and what stays true → how to tell →
what was observed**. A small bug can carry this in one sentence. Do not require
phase reports, a new document per task, a database or a narrated checklist.

| Unresolved question | Use only the relevant guidance | Carry forward |
|---|---|---|
| What happens today, and where? | [Explore](../skills/exploring-a-codebase/SKILL.md) when the path is unfamiliar | Reachable entry, owner, callers and current observation. Do not rewrite intent to match a bug. |
| What must change? | [Design](../skills/designing-changes/SKILL.md) when the outcome or boundary needs a decision | Concrete example, invariant and affected consumers. Resolve consequential ambiguity before dependent edits. |
| Can the owner support it safely? | Compare direct extension with the smallest decomposition. [Survey](../agents/architecture-surveyor.md) for missing ownership facts. | Extend directly or name the blocked contract. If blocked, protect it, refactor, verify unchanged behavior, then add the feature. |
| How will we prove and debug it? | [Plan](../skills/planning-changes/SKILL.md) for dependent changes; otherwise decide inline before coding | Final observation, plausible counterexample and signals needed to distinguish likely causes. |
| What should we build now? | Implement the smallest complete behavior with [tests](../skills/writing-tests/SKILL.md) and [diagnostics](../skills/writing-logs/SKILL.md) where needed | Working path, meaningful failure case and usable diagnostic evidence. Reuse existing signals. |
| Did it work? | [Inspect own work](../skills/reflecting-on-changes/SKILL.md), [verify](../skills/verifying-changes/SKILL.md) the intended result, [request review](../skills/reviewing-code/SKILL.md) when due | Actual result against the criterion, remaining gaps, independent review status. Recheck after edits. |
| What must survive? | Reconcile the owning feature note with the change; [capture decisions](../skills/capturing-decisions/SKILL.md) that cannot be reconstructed | Current rule, meaningful history and links to checks in project-owned artifacts. No copy of general kit guidance. |

These are questions, not mandatory calls. Do not load every linked discipline.
For a formatting-only edit, inspect the output and run applicable project checks;
there is no new business rule, trace, architectural survey or workload to invent.
For substantial work request independent review, and always request it before
merging to the default branch. If unavailable, report it pending. Self-review
cannot satisfy it. Do not merge as a side effect of finishing development.

## When evidence disagrees

- **Wrong outcome:** [debug](../skills/debugging-systematically/SKILL.md) the first divergence. Repair the identified cause, then replay the original scenario and affected checks.
- **Cannot distinguish causes:** improve the smallest missing observation and reproduce. A log message is not proof of durable state.
- **Wrong boundary:** return to the owning contract, protect behavior and re-evaluate extension. Do not stack local fixes on a broken assumption.
- **Conflicting intent:** surface the concrete disagreement. Do not weaken the test to match the implementation.
- **Unavailable check or no new evidence:** name what remains unverified and the next useful action. Do not keep retrying to obtain green output.

## Walkthrough: support a second account

The product requires isolation. A's delayed response appears after switching to B.
Before editing, choose a final check: switch while A is in flight, release A,
then reopen B offline. Observe both the rendered rows and restored snapshot.
If the product has not decided whether A's data may remain on disk, ask only
when the implementation depends on that retention decision.

Trace the write and the render callback separately. If storage assumes a single
owner, first isolate ownership and rerun existing single-account restoration.
Then implement account scoping and reject obsolete completions. During development,
use safe request correlation to distinguish a stale callback from a wrong cache
read. If the screen passes but relaunch fails, investigate persistence; do not
add another UI guard. Record the isolation rule and its check beside the feature.

Contrast: filtering already visible rows changes neither storage nor networking.
Check that clearing the filter restores the rows without another fetch. Stop.

## Delivery decision

Maintain **one short shared workflow** for change requests, with situational
links to existing disciplines. Direct review, debugging and explanation requests
can enter at their specialty without traversing the entire workflow. A specialist
returns an observation or decision, not a command to restart from the beginning.

- A larger trigger table alone cannot explain transitions. A mandatory sequence
  adds cost to small changes. Separate playbooks for every task duplicate rules.
- Claude can point to the workflow from session routing. Codex needs a discoverable
  equivalent generated from the same source, not a dependency on Claude hooks.
  A checkout reader needs a plain path and resolvable local references. Choose
  the smallest packaging that supplies all three; do not copy this design into
  project instructions or install new infrastructure.
- Keep research, examples and implementation history outside the common prompt.
  Automate facts tools can establish, such as skipped counts. Leave product
  intent, appropriate decomposition and evidence sufficiency to judgment.

**First slice:** make a settled change proceed, an ambiguous one ask, and a
design-only request stop. Connect existing design, planning and execution
instructions without weakening review or explicit approvals. Check those three
routes on the source and generated package before expanding the workflow.
