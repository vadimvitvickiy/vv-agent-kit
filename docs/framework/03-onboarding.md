# 3. Product understanding before setup

[Claude memory](https://code.claude.com/docs/en/memory) describes loading
nested guidance on demand. [Codex](https://developers.openai.com/codex/guides/agents-md)
builds its chain toward the working directory. Replacing two host files with
one link can therefore change scope. [Git ignore semantics](https://git-scm.com/docs/gitignore)
also mean ignoring a parent can hide shared skills inside it.

## Decision and audit

Treat product discovery as read-only by default and configuration as a separate
request. A language inventory cannot identify whether a directory is a library,
app or fixture. Follow a user action, API call or command through the selected
target to its effects. Recover owners, constraints and the nearest check; do
not infer policy from the example. Follow another path only if that distinction
matters. Update the picture gradually when touching other features.

The shared [exploration discipline](../../skills/exploring-a-codebase/SKILL.md)
owns discovery. Host commands choose destinations and permission checks. Existing
architecture notes and maps are optional, not templates every repository must
adopt. A useful answer names a verified path, a rule that constrains it and an
open question if present. A second setup request on a complete project should
not rewrite its instructions, add scripts or change ignore rules.
