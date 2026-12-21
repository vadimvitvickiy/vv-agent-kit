# Stack guidance

For everyday [Swift decisions](swift/README.md), including test design and
review, follow the matching guide. Use the affected target, not a repository
label. For Go and backend work use the project's procedures and the relevant
build or database resources below. Guidance alone grants no setup authority.

## Optional stack onboarding

Use this after [project investigation](../framework/workflows/adopt.md) when
selecting tools or procedures. A report can recommend options; adding tooling
requires separate authorization. A project can adopt the methodology alone.

| Confirm from the actual build or deployment | Select only what is missing |
|---|---|
| Xcode workspace, project generator or Swift package | [Swift onboarding](swift/onboarding/README.md): Xcode builds, test evidence, lint, test support, navigation and editor tools |
| Go modules, workspace and package boundaries | [Go onboarding](go/onboarding/README.md): build, vet, tests, lint and formatting |
| Local PostgreSQL services or SQL migrations | [Backend onboarding](backend/onboarding/README.md): local database, Compose and migration checks |

A Go service can use both Go and backend resources. An embedded project or
fixture is not evidence that the whole repository needs its stack. For other
stacks use the verified native project commands, not guessed wrappers.

1. **Inventory first.** Trace one normal build and test path through existing
   scripts, CI and project instructions. Name what works and the specific gap.
2. **Choose per capability.** Propose keep, adapt or add, stating destination,
   dependencies and side effects. Diff collisions including shared libraries;
   never overwrite existing files, follow unexpected symlinks or change tools,
   permissions, Git hooks or ignore rules implicitly. Keep unrelated stacks
   in their existing component roots rather than competing for `scripts/test.sh`.
3. **Apply only the agreed subset.** Preserve executable bits and relative
   paths. `scripts/` examples expect to live one level below the project root.
   For local outputs merge only relevant [ignore patterns](../templates/gitignore.fragment).
   Do not copy this catalog, unselected resources or unresolved kit links.
4. **Verify and record.** Run the relevant safe check from the intended root.
   Check selected targets, actual cases and outputs; distinguish a skipped tool
   from success. Record working commands, residual prerequisites and limitations
   in the project's rulebook or linked procedure. Repeating setup with unchanged
   inputs should propose no replacements.
