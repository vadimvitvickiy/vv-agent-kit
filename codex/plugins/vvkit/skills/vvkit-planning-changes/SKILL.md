---
name: vvkit-planning-changes
description: "Use when an agreed design needs turning into an implementation plan, when a written plan is about to be carried out, or when resuming a plan part-way through after a break or a compaction."
---

# Planning changes

**A plan is the design turned into steps someone with no context can execute.** A fresh subagent, a
later session, or you after a compaction sees the plan and nothing else; whatever it leaves implicit
gets reinvented, differently.

## Codex runtime

Load referenced skills by reading their SKILL.md. Surveyor, reviewer and runner
skills are role instructions, not registered agent types or enforced tool allowlists.
Use a generic subagent only when delegation is available and permitted; otherwise
perform the role inline. Follow the active session's model, context and permission
rules. User authorization takes precedence over imported workflow approval gates.
Claude hooks and plugin commands are not active in this package. Existing
`.claude/context/` paths refer to project documents, not Codex configuration.

Use the requested outcome and settled constraints as the design. If a product
choice remains, use `$vvkit-designing-changes` to resolve it. A plan-only request
ends with the plan. A local correction with a known check needs no separate file.

## Plan the final observation first

For each outcome, name the starting state, action and expected effect. Identify
where to observe it independently and one plausible implementation that would
fail. Choose the real entry point for critical journeys. Where performance or
capacity matters, identify the baseline, workload and target before editing.

Use `$vvkit-writing-tests` for the behavioral check. When different causes share
a symptom, identify the signal that distinguishes them. Include any missing
instrumentation and a controlled failure in the implementation task itself —
`$vvkit-writing-logs`. Plan how to verify the result even if the logs look right.

## Map the files before the tasks

- List each file created or changed and its one responsibility. This is where the decomposition is
  decided; tasks follow from it.
- Reuse design findings. Check missing ownership facts inline or use
  `$vvkit-architecture-surveyor` if an independent survey is useful and authorized.
- Files that change together stay together. Follow the existing layout. Split a file the plan already
  touches if it has grown unwieldy; leave untouched files alone.

## Size tasks by what a reviewer could reject

- A task is the smallest unit with its own test cycle that a reviewer could reject while approving its
  neighbor. Fold setup and scaffolding into the task that needs them.
- Each task names:
  - **Files** — exact paths to create, modify and test.
  - **Interfaces** — what it consumes and produces, with exact names and types. An implementer sees
    only its own task.
  - **Steps**, test-first, each with the command and its `Expected:` output.
- **Repetitive work across many sites:** one task does a unit by hand, the next builds the script that
  matches it for the rest.

## Carry the constraints verbatim

- Open with the goal in one sentence, the approach in two or three, the design's path, and the
  project-wide constraints — version floors, naming rules, platform requirements — copied exactly. A
  paraphrased constraint is a second constraint.
- Add a **review focus**: inputs and failure modes the design implies but no task's tests exercise. A
  design's silence on an input is not permission to break on it. For each, add the test to the task
  that owns the code.

## No placeholders

Each is a defect, because the executor fills it with a guess:

- "TBD", "TODO", "similar to Task 3" — tasks get read out of order.
- "Add error handling", "handle edge cases" — which errors, which inputs?
- "Write tests for the above" with no test in the step.
- A name or type used in one task and defined in none.

## Review it against the design

- Every requirement points to a task that implements it.
- Every name and signature is spelled the same where produced and consumed — `clearLayers()` in Task 3
  and `clearAllLayers()` in Task 7 is a bug found here for free.
- For a prerequisite refactor, check preserved behavior before adding the new one.

## Carrying it out

Only when implementation is requested and required approvals are in place,
read `references/executing-a-plan.md` and continue at **Implement, check and
respond to evidence** in `$vvkit-developing-changes` for the first unfinished
task. Work inline by default. Use `$vvkit-delegating-work` for authorized handoffs.

## Before handing the plan over

- [ ] The intended behavior, constraints and any required approvals are explicit
- [ ] Every task has files, interfaces, and test-first steps with expected output
- [ ] Constraints are copied, not paraphrased
- [ ] The review focus lists what no test covers yet, or says nothing is missing
- [ ] No placeholder survives, and every name matches across tasks
