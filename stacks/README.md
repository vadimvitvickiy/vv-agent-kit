# Stack guidance

For everyday [Swift decisions](swift/README.md), including test design and
review, follow the matching guide. Use the affected target, not a repository
label. For Go and backend work use the project's procedures and the relevant
build or database resources below. Guidance alone grants no setup authority.

## Stack capabilities

Use this during [personal orientation](../framework/workflows/adopt.md) to
recognize existing capabilities and gaps. Do not copy tools, change ignore
rules, install hooks or edit project configuration for vvkit. The examples
below are references, not onboarding actions. Adapting a tool for the team
requires a separate authorized product task.

| Confirm from the actual build or deployment | Reference material |
|---|---|
| Xcode workspace, project generator or Swift package | [Swift onboarding](swift/onboarding/README.md): Xcode builds, test evidence, lint, test support, navigation and editor tools |
| Go modules, workspace and package boundaries | [Go onboarding](go/onboarding/README.md): build, vet, tests, lint and formatting |
| Local PostgreSQL services or SQL migrations | [Backend onboarding](backend/onboarding/README.md): local database, Compose and migration checks |

A Go service can use both Go and backend resources. An embedded project or
fixture is not evidence that the whole repository needs its stack. For other
stacks use the verified native project commands, not guessed wrappers.

Trace a normal build and test path through existing instructions, scripts and
CI. Distinguish documented procedures from verified commands. Keep personal
observations outside the repository. Runner examples may assume a specific
layout; do not run them against a different target without checking paths,
permissions, destinations and side effects.
