# 1. What actually needs to change?

**Finding:** start with conflicts in the instructions already shipped. Adding
another general engineering skill would give the agent two answers, not one.
This is a source audit at `1facbff` (unchanged shipped content at `9a0ad6d`),
not a claim about how often an agent follows any instruction.

## Follow one request through the kit

Suppose a product owner specifies which cached results a second account may
see. They authorize the change but name no files. The agent has no subagents.

| Stage | Useful behavior to keep | Conflict or gap |
|---|---|---|
| [Discovery](../../skills/exploring-a-codebase/SKILL.md) | Verify maps with live search and history. | “The code wins” could erase the isolation rule when the cache violates it. |
| [Design](../../skills/designing-changes/SKILL.md) | Inspect before asking; test assumptions. | The exception for explicit requests coexists with distinct approvals for design, plan and code. Background survey is expected beyond one-sentence changes. |
| [Planning](../../skills/planning-changes/SKILL.md) | Size work by independently reviewable behavior. | Requires a survey if missing and asks the user to select execution topology. Neither resolves a product ambiguity. |
| [Execution](../../skills/planning-changes/references/executing-a-plan.md) | Record what actually ran and review the whole branch. | A saved completion line can outlive its inputs. Recheck relevant evidence before relying on it. |
| [Testing](../../skills/writing-tests/SKILL.md) | Already rejects mock echoes and implementation-derived answers. | The [Swift runner](../../plugins/swift/templates/scripts/test.sh) can overstate passes. See [probe](05-behavioral-tests.md). |
| [Diagnostics](../../skills/writing-logs/SKILL.md) | Distinguishes clients from services. | Dense client logging and whole-model guidance compete with privacy and diagnostic relevance. |
| [Verification](../../skills/verifying-changes/SKILL.md) | Check scope, actual counts and brief against diff. | A checklist alone does not demonstrate account isolation through the running product. |

## Where changes belong

The [session hook](../../hooks/using-vvkit.md) routes Claude by situation. The
[Codex builder](../../scripts/build-codex.py) inserts host guidance: roles can
run inline, user authorization takes precedence, Claude hooks are inactive.
The [generated plan](../../codex/plugins/vvkit/skills/vvkit-planning-changes/SKILL.md)
still tells the reader to launch a survey and ask how to execute. Fix policy at
the source, then inspect generated instructions as a reader, not just a diff.

[Agent Skills](https://agentskills.io/specification) separates discovery
metadata, instructions and resources. Use that split to keep details off the
common path. [Google's review guide](https://google.github.io/eng-practices/review/reviewer/looking-for.html)
asks reviewers to challenge design, overengineering and tests. Retain the
[existing independent review request](../../skills/reviewing-code/SKILL.md)
after substantial work and before default-branch integration. It is not a
reason to require a second author or permission for each ordinary step.

**First policy check:** compare a settled request, an ambiguous request and
an explicit approval hold on both hosts. The first proceeds, the second gets
one decision question, the third waits. No delegation without permission;
independent review that cannot run stays pending. A text match cannot prove
those outcomes. See [evaluation](08-agent-evaluation.md).
