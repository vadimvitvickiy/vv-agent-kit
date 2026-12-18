---
name: choosing-subagent-models
description: Use when about to launch any subagent — a research or exploration agent, a reviewer, an implementer, a parallel fan-out, or a fork.
---

# Choosing subagent models

**Choose within the host's permissions and the user's budget.** Selection
never grants permission to delegate. If the host fixes the model, adapt the
brief instead. Do not promise capability, price or independence from a label.

- A known command with a checkable result needs little context. For unfamiliar
  code, include entry points and ask for evidence distinguishing alternatives.
  For judgment, provide the relevant constraints and an independent way to
  challenge the answer. Follow `vvkit:delegating-work` for accepting results.
- Diagnose a miss before spending more. Retry only with a material change to
  scope, evidence or available capability. A change of model must be allowed
  and address a demonstrated limitation. Otherwise take the decision back or
  report it unresolved. Do not remove required independent review.

## Claude Code launch details

For ordinary launches under the kit gate, specify an available `model` alias
(`haiku`, `sonnet` or `opus`). A fork, namespaced role or agent with a defined
model may pass the gate without an override. Check the actual effective setting;
passing the hook does not prove which model ran. Other hosts follow their own
selection and inheritance rules, not these aliases.
