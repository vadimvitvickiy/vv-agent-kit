---
name: choosing-subagent-models
description: Use when about to launch any subagent — a research or exploration agent, a reviewer, an implementer, a parallel fan-out, or a fork.
---

# Choosing subagent models

**Apply the host’s native model rules after delegation is authorized.** For
managed external workers, use the profile selected under `vvkit:delegating-work`.
The aliases below belong to Claude Code only. Forks inherit their parent's model.
For ordinary Claude launches specify the model unless the agent definition supplies it.

## Defaults for authorized Claude launches

| The subagent's job | Model |
|-|-|
| Mechanical and fully specified — read a known file and extract a value, run a known test, build or lint command and report its output, summarize a log, apply a change whose exact text is given — where one command proves it done | `haiku` |
| Gathering — web research, codebase exploration, "where is X", reading code to answer a question, implementing a plan task whose code is written out, reviewing one task's diff | `sonnet` |
| Judgment — design and architecture, debugging after a fix has already failed, security review, the final review of a branch, implementing from prose where decisions are still open | `opus` |

## Respect the route

- Honor the requested model and host constraints. If they conflict, explain the
  blocker. The defaults above are suggestions for otherwise unspecified work.
- Keep a named agent's model when it fits. Check for a host override such as
  `CLAUDE_CODE_SUBAGENT_MODEL` before claiming which model ran.
- A failed test is a result. For missing context, clarify the assignment.
  For denied access or quota, report the blocker. Do not switch providers.
- `KIT_SUBAGENT_MODEL_GATE=0` disables the Claude launch check.
