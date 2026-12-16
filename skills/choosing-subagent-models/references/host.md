# Claude Code launches

Use this reference only in Claude Code. Check the active agent definition and
host configuration. Preserve intentional inheritance, including forks. When
a definition or host setting supplies the model, avoid a conflicting launch
override. Otherwise the kit's optional launch check requests a model alias
for ordinary agents. `KIT_SUBAGENT_MODEL_GATE=0` disables the check.

When selection is authorized and unspecified, consider a lower-cost available
alias for mechanical checks, a general model for gathering evidence and a
strong reasoning model for ambiguous decisions. Existing preferences win.
Use only aliases offered by the host. A definition can also use a model ID
or `inherit`. Check effective selection when it matters. An environment
default alone may have exceptions.

See [Claude Code model selection](https://code.claude.com/docs/en/sub-agents#choose-a-model).
