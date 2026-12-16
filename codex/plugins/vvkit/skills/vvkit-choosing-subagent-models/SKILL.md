---
name: vvkit-choosing-subagent-models
description: "Use when selecting a model or context strategy for an authorized worker."
---

# Choosing a worker

Keep the coordinator and worker choices independent. Start with the requested
route and check that the host permits the role, input and destination. If the
route is unavailable, report the missing capability. Never silently substitute
another provider or grant additional access.

## Codex runtime

Load referenced skills by reading their SKILL.md. Surveyor, reviewer and runner
skills are role instructions, not registered agent types or enforced tool allowlists.
Use a generic subagent only when delegation is available and permitted; otherwise
perform the role inline. Follow the active session's model, context and permission
rules. User authorization takes precedence over imported workflow approval gates.
Claude hooks and plugin commands are not active in this package. Existing
`.claude/context/` paths refer to project documents, not Codex configuration.

## Route and context

- For native delegation, follow the active host's inheritance and override
  rules. Consult the [host notes](references/host.md) only if they match this
  host. Give a fresh worker the necessary context. Share history only when its
  entire contents are within scope.
- For a managed worker, use the approved profile and the task's dispatch
  contract. A local prerequisite check cannot prove which model ran.
  Report the requested model separately from any confirmed execution details.
- Match guidance to the assignment. Leave the approach open for a capable
  worker. Supply ordered checks and examples for known gaps. Keep the same
  acceptance criteria and evidence requirements.

When work fails, distinguish a failed check from missing context, denied
access or quota. Reconcile an unknown outcome before retrying. Follow the
workflow's retry policy and return unresolved decisions to the coordinator.
