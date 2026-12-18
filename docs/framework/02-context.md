# 2. Context follows a question

[Anthropic's context engineering guide](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)
favors lightweight pointers and retrieval at decision time. [Lost in the Middle](https://arxiv.org/abs/2307.03172)
shows position sensitivity in retrieval tasks, not a universal limit for software
work. The [Agent Skills specification](https://agentskills.io/specification)
separates discovery metadata, bodies and optional resources. Loading every
linked reference defeats that separation.

## Decision and audit

Keep scope, approvals, current invariant and unresolved question in view.
Fetch the deciding source, then retain a location, observed fact and caveat.
Discard duplicate output before constraints. Reopen evidence when the relevant
input or active target changes. Do not assign arbitrary token quotas by model.

In a large checkout, local search is authoritative for current text. Context
Mode or another permitted index can locate material faster across repeated
lookups, but can mix worktrees or lag edits. Check its project binding and
source revision; if unknown, reread the local source. Neither automatic hooks
nor a network service are required. Never index private inputs without authority.

Check: switching branches after finding a cached caller must reopen that caller.
A moved path requires relocating a fact, not resurveying the whole project.
A small formatting correction does not require the architecture history.
