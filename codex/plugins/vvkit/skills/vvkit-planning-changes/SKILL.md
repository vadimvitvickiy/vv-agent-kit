---
name: vvkit-planning-changes
description: "Use when an agreed design needs turning into an implementation plan, when a written plan is about to be carried out, or when resuming a plan part-way through after a break or a compaction."
---

# Planning changes

**Scope:** Answer the requested question. A reference does not authorize edits,
delegation, external actions or integration. Return evidence and limits to the caller.

## Codex runtime

Load referenced skills by reading their SKILL.md. Surveyor, reviewer and runner
skills are role instructions, not registered agent types or enforced tool allowlists.
Delegate only when available and permitted. Inline analysis is not independent
review. Respect session, project and user limits; never override required approvals.
Claude hooks and plugin commands are not active in this package. Existing
`.claude/context/` paths refer to project documents, not Codex configuration.

**Plan around changes a reviewer can accept independently.** Explain what
another engineer needs to continue without reconstructing the conversation.

Use the requested outcome and settled constraints as the design. If a product
choice remains, use design (`$vvkit-designing-changes`) to resolve it. A plan-only request
ends with the plan. A local correction with a known check needs no separate file.

## Plan the final observation first

For each outcome, name the starting state, action and expected effect. Identify
where to observe it independently and one plausible implementation that would
fail. Choose the real entry point for critical journeys. Where performance or
capacity matters, identify the baseline, workload and target before editing.

Use testing (`$vvkit-writing-tests`) for the behavioral check. When different causes share
a symptom, identify the signal that distinguishes them. Include any missing
instrumentation and a controlled failure in the implementation task itself —
observability (`$vvkit-writing-logs`). Plan how to verify the result even if the logs look right.

## Check feasibility where uncertain

If the plan relies on an unfamiliar target, dependency, runtime or permission,
check that prerequisite before making it the only route to verification. Use
existing project tools. Do not turn routine work into an environment audit.

If blocked, distinguish what can still be established from what needs the
missing environment. An isolated component check can establish a decision
rule, not real integration. Continue independent work within scope. Do not
build a substitute application, change infrastructure or relax a required gate
just to obtain a result. Report the missing check and what would unblock it.

## Organize by responsibility

- Start with the requested result, the decisions already made and constraints
  that affect the work. Link to authoritative rules; quote exact limits when
  needed. Reuse earlier exploration instead of repeating it.
- Identify the owner of each change and its affected callers. Order tasks by
  dependency, not by file or test suite. Keep setup with the behavior it enables.
  For a prerequisite refactor, preserve the old contract before adding the new one.
- Specify shared interfaces precisely where tasks meet. Include what each side
  must distinguish on failure. Leave private mechanics to the implementer unless
  the project or a concrete constraint requires a particular approach.
- Give each task a clear stopping condition. Name the relevant observation,
  not a transcript of commands. For a bug start with the failing example.
  For an architectural decision explain which caller or constraint rules out
  the alternative. Use the project's required checks and test-first practices.

## Review the handoff

Can a fresh reader locate the owners, follow the order, see which requirement
is satisfied by each change and identify any unresolved decision? Compare
producer and consumer expectations. Resolve mismatches or flag the specific
choice that blocks dependent work. Do not invent file names or expected output.

## Carrying it out

Only when implementation is requested and required approvals are in place,
read execution and recovery (`references/executing-a-plan.md`) and continue at **Implement, check and
respond to evidence** in the change workflow (`$vvkit-developing-changes`) for the first unfinished
task. Work inline by default. Use delegation (`$vvkit-delegating-work`) for authorized handoffs.

<!-- Generated from framework/; edit the source, not this file. -->
