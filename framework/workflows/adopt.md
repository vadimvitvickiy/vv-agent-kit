# Personal project orientation

vvkit is a developer tool, not a project dependency. Both routes start
read-only and work without persistent storage. Never put kit instructions,
private notes, paths, scripts, hooks or ignore rules in the product for setup,
even as untracked files. Do not remove existing team guidance or require
another developer to install anything. Client installation is separate.

## vvkit init

Orient this developer to the current product. Do not execute `vvkit init`
recursively, initialize Git, launch the product or install tools.

1. Confirm the target, revision and scope. Read applicable project instructions
   and follow [product investigation](../references/project-investigation.md)
   to the actual build, owners, dependencies and architecture. Assess the
   [engineering contract](../disciplines/project-guidance.md#establish-the-engineering-contract)
   against real callers. Cite existing sources rather than copying them.
2. Distinguish approved constraints and scoped exceptions from conventions,
   apparent violations and open questions. Explain which decision would change
   the implementation. Resolve technical facts independently; ask the project
   owner only about material uncertainty in intent or authority.
3. Trace one representative rule to its [observable expectation](../disciplines/knowledge.md#behavioral-contract),
   responsible boundary and check. For a runtime claim [identify a safe observation](../disciplines/verification.md#find-a-runnable-observation).
   Compare the relevant [stack](../../stacks/README.md), manifests, CI and
   existing commands. Distinguish documented, available and actually verified.
   Do not run project scripts, fetch dependencies or inspect secrets.
4. Return a concise orientation: what governs the work, where to start, how to
   check it, missing capabilities and unresolved decisions. Separate personal
   [activation](../disciplines/project-guidance.md#make-vvkit-standing-guidance)
   from [project readiness](../disciplines/project-guidance.md#verify-readiness).
   Mention the [personal knowledge choice](../disciplines/knowledge.md#personal-notes)
   when permitted and undecided; onboarding never enables it.
   Missing vvkit references in the repository are **not** a gap.

Stop with the report. If the developer requests retention, use the
[private knowledge boundary](../disciplines/knowledge.md#personal-notes).
Rerunning init reassesses; it does not reset or upgrade anything.

## vvkit reconcile

Review the specified scope or the most relevant project routes. Compare any
explicitly supplied private knowledge with current instructions, actual callers,
checks and decisions. Follow [exploration](../disciplines/exploration.md) for
disputed facts. Reopen stale assumptions, preserve still-supported exceptions
and report conflicting authority. Age alone is not evidence of drift.

Report the source, consequence and proposed correction for each material gap.
With permission, reconcile only the affected **private notes**. Verify their
references against the current target; leave correct material untouched.
Never treat a private correction as a policy change. If a team document is
wrong, report it to its owner. Repairing product documentation or tools is a
separate project task, not a vvkit setup option. Report scope and limits.
