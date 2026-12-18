# Using vvkit

For a requested implementation or resumed change, start with `vvkit:developing-changes`.
For a standalone question, design, investigation or review, go directly to the
matching discipline and stop at the requested result. Use the Skill tool to load
relevant guidance before acting on that part of the task. Do not preload later
stages just because their triggers may apply eventually.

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
| Considering an authorized handoff | `vvkit:delegating-work` |
| About to launch any subagent | `vvkit:choosing-subagent-models` |
| A commit message, a pull request, or integrating a finished branch | `vvkit:committing-changes` |
| A merge, rebase or cherry-pick conflicts, or crosses a refactor | `vvkit:resolving-conflicts` |
| Starting in an unfamiliar repo, or locating code | `vvkit:exploring-a-codebase` |
| Writing a constructor, or adding a parameter as a test seam | `vvkit:injecting-dependencies` |
| Writing comments or doc comments | `vvkit:writing-comments` |
| Planning or checking runtime diagnostics, logs, traces or metrics | `vvkit:writing-logs` |
| Feature rules, edge cases or decision rationale need preserving | `vvkit:capturing-decisions` |
| Editing a CLAUDE.md or AGENTS.md | `vvkit:writing-project-instructions` |
| Authoring a skill, agent, command or hook | `vvkit:writing-skills` |

Stack plugins — `vvkit-swift` — add skills to the matching one above; their descriptions say when.
A stack plugin is installed only in projects that use it; elsewhere its skills are simply absent.

Reuse skills already in context. Where the user's instructions or a project's CLAUDE.md conflict with a skill,
they win.
