# {{PROJECT_NAME}}

{{PROJECT_SUMMARY}}

## Critical rules

1. **Never commit or stage without an explicit request.**
2. Respect project approval requirements and pause for consequential ambiguity.
3. Never hand-edit generated files. Regenerate them.

## Engineering workflow

Start implementation with `vvkit:developing-changes`. Follow the existing
feature documentation and decision records. Preserve lasting rationale with
`vvkit:capturing-decisions`, not in private session notes.

## Commands

```bash
{{BUILD_CMD}}   # build
{{TEST_CMD}}    # test
{{LINT_CMD}}    # lint
```

## Git

Working branch `{{WORKING_BRANCH}}`; release branch `{{MAIN_BRANCH}}`.

## Known debt

Recorded so it is not rediscovered, not scheduled.
