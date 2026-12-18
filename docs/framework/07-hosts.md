# 7. Make delivery optional

The [Agent Skills specification](https://agentskills.io/specification) defines
filesystem resources. [Codex discovery](https://developers.openai.com/codex/skills)
and [Claude discovery](https://code.claude.com/docs/en/skills) are host features,
not prerequisites for reading engineering instructions. A standalone checkout
has neither automatic invocation nor enforced role permissions.

[Start here](../../START.md) routes a reader to the same shared source as the
adapters. Ordinary role instructions keep explicit tool boundaries but no
model pins. Remove the launch gate, provider chooser and preset permission
file. Do not remove existing users' settings. Optional installation commands,
plugin manifests and native tool restrictions remain adapter details.

Counterexample: a host can read the reviewer role but cannot start a second
reader. It may inspect the code inline. It must not report independent review,
issue itself permission, or merge past a required review. A host without hooks
must still validate the requested outcome. An installer is not a workflow.
