# Using vvkit

Select the skills needed for this task. Read the applicable body and relevant
references before relying on a rule. Check what the instructions actually cover.
For a narrow request, leave unrelated procedures unloaded.

Honor Solo mode before routing work. Keep all roles on the active model,
including self-review and test execution. Use deterministic tools directly.

| Situation | Skill |
|-|-|
| A change is asked for and the approach is not agreed yet | `vvkit:designing-changes` |
| An agreed design needs a plan, or a plan is being carried out or resumed | `vvkit:planning-changes` |
| A test fails, something errors, or behavior does not match expectation | `vvkit:debugging-systematically` |
| Adding or changing behavior, fixing a bug, or judging a test | `vvkit:writing-tests` |
| Auditing a test suite, or deleting, merging or rewriting tests | `vvkit:pruning-tests` |
| Deciding what to build or run, or about to say work is done, fixed or passing | `vvkit:verifying-changes` |
| Code was just written or changed, before reporting it done | `vvkit:reflecting-on-changes` |
| Reviewing a diff, asking for a review, or receiving one | `vvkit:reviewing-code` |
| Work spans several files, or subagents are on the table | `vvkit:delegating-work` |
| About to launch any subagent | `vvkit:choosing-subagent-models` |
| A commit message, a pull request, or integrating a finished branch | `vvkit:committing-changes` |
| A merge, rebase or cherry-pick conflicts, or crosses a refactor | `vvkit:resolving-conflicts` |
| Starting in an unfamiliar repo, or locating code | `vvkit:exploring-a-codebase` |
| Writing a constructor, or adding a parameter as a test seam | `vvkit:injecting-dependencies` |
| Writing comments or doc comments | `vvkit:writing-comments` |
| Adding log statements, or choosing a log level | `vvkit:writing-logs` |
| A decision or rationale would otherwise be lost | `vvkit:capturing-decisions` |
| Editing a CLAUDE.md or AGENTS.md | `vvkit:writing-project-instructions` |
| Authoring a skill, agent, command or hook | `vvkit:writing-skills` |

Stack plugins — `vvkit-swift` — add skills to the matching one above; their descriptions say when.
A stack plugin is installed only in projects that use it; elsewhere its skills are simply absent.

Honor user instructions, repository requirements and host permissions.
Reuse applicable guidance already in context. Reopen it if a handoff or
compaction removed the details needed for the next decision.
