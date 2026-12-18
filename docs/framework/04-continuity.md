# 4. Recover the decision, not a transcript

[Anthropic's long-running work study](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)
uses progress records and version history across context windows. [AWS on
idempotent operations](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/)
explains the danger of retrying an ambiguous effect. Borrow reconciliation,
not mandatory commits, a global feature list or a task database.

## Decision and audit

The project owns durable intent. The current conversation owns tentative
reasoning. An existing authorized plan or handoff holds the last observation,
incomplete work and next decision. Never promote a temporary workaround or a
private preference into a project rule. Treat autonomous execution, approval
and evidence of completion as separate facts.

Trace: a previous session submitted a migration and lost the reply. A new
session can verify local edits from the diff, but must inspect the destination
before replaying the write. A completed migration with an old verification
summary needs a check, not a second migration. Unknown remote state plus
non-repeatable effects requires a pause. A changed requirement invalidates
the acceptance rationale even if the build is identical. A checkout without
private notes can still use the current request, project rules and history.
