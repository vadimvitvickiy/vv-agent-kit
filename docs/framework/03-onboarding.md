# 3. Product understanding before setup

Preserve the applicability of nested instructions when changing entry files.
[Git ignore semantics](https://git-scm.com/docs/gitignore)
also mean ignoring a parent can hide shared skills inside it.

## Decision and audit

Treat product discovery as read-only by default and configuration as a separate
request. A language inventory cannot identify whether a directory is a library,
app or fixture. Follow a user action, API call or command through the selected
target to its effects. Recover owners, constraints and the nearest check; do
not infer policy from the example. Follow another path only if that distinction
matters. Update the picture gradually when touching other features.

The shared [exploration discipline](../../framework/disciplines/exploration.md)
owns discovery.  Existing
architecture notes and maps are optional, not templates every repository must
adopt. A useful answer names a verified path, a rule that constrains it and an
open question if present. A second setup request on a complete project should
not rewrite its instructions, add scripts or change ignore rules.
