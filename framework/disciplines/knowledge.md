# Capturing decisions

**Keep current behavior rules near their owner and preserve why they changed.**
Use project artifacts, not conversation history, for facts the next engineer needs.

## Personal notes

Keep feature intent discoverable without imposing a documentation system.
Use existing project sources first. By default give a concise handoff in the
reply. Only read an explicitly identified private notebook for this project
when permitted. Persist notes only with the developer's approval and where
project data policy allows, at a verified private location outside the checkout.
Confirm the target, branch and scope before reusing notes; never infer identity
from a folder name or reuse another worktree's progress without confirmation.
If storage is unavailable or disallowed, stay session-only. Do not bypass
sandbox limits, copy source, secrets or transcripts, or include personal
paths or notes in contributions. Private observations and preferences confer
no authority. Recheck cited decisions at their project source.

## Maintain the feature note

- For each affected feature, retain the consequential intent and checks. Use
  the project's existing records and conventions. Create or edit a team record
  only as an authorized product deliverable, never just because vvkit is in use.
  Otherwise use the personal route above. Required team documentation cannot
  be replaced by private notes; report missing write authority. Link external
  rules instead of copying them. Do not document unrelated features.
- Read before editing. Update changed requirements, reasons and references
  alongside the code. Leave accurate records unchanged. For read-only work
  or missing write authority, report gaps without writing.
- Keep a [behavioral contract](#behavioral-contract) in product language.
  Preserve why constraints matter. Do not invent history for undocumented behavior.
- Compare the diff with the note. For an intentional change update the rule,
  record the date, reason and prior decision, and update checks together. For
  a fix preserve the rule. For a refactor repair moved references, not history.
- For a feature spanning modules, keep one behavioral authority. Link to it
  from each affected area; do not make competing copies. When moving a feature,
  update incoming links. When splitting it, assign each rule to one successor
  and preserve links to shared rationale. For retirement, remove active claims
  and mark historical decisions superseded rather than silently deleting them.
- On first touch without a specification, recover approved intent from the
  request and decisions. Label observations and unresolved behavior separately.
  A defect or workaround is not a requirement by default.
- A fresh reader should be able to predict the edge case, find its check and
  tell which rule applies now. Omit file inventories and commit-by-commit logs.

## When a decision changes

Distinguish the proposal, approved scope, actual rollout and verified outcome.
None establishes the next. Link the decision and any effective condition; no
status registry is needed. When a rule changes only for new records, a reader
must still find the rule and check for existing records. An unsupported old
client is not the same as an approved compatibility exception.

For a reversal, point from the superseded decision to its successor and keep
why it changed. Recheck dependent exceptions, migrations and affected callers.
Reverting code does not by itself reverse policy or undo stored effects.

## Behavioral contract

Describe the approved rule and its source. Define terms whose interpretation
changes the outcome. For each consequential distinction, give a starting
condition, action and observable result. Identify the invariant
that must survive retries, failures or refactoring and link the check that
would catch its loss. Reuse existing headings; a sentence may suffice.
No separate registry or IDs unless the project requires them.

For example, suppose an approved search rule says the latest query wins.
Start two searches and complete the older one last. The newer results must
remain visible. Link the out-of-order response test. This rule alone does
not say what to display if the newer request fails.

Separate approved exceptions from legacy deviations, defects, assumptions and
open choices. Keep cross-feature guarantees at their project authority and
link them here. Keep individual run results in the handoff, not in policy.

## Keep progress separate from intent

Use the existing project decision or design home for durable reasoning.
Ask before imposing a new directory. A personal preference belongs in
permitted user settings, not the team's product specification.

Only for interrupted work or a handoff, update the existing plan or an
approved private location. If none exists, give a short handoff in the reply.
Keep the goal and constraints, last checked revision plus pending edits, what
was observed and what was not, uncertain side effects and next useful action.
Link authoritative sources. Omit secrets, raw transcripts and speculative
instructions. Retire temporary progress when finished; retain lasting decisions.

With or without a handoff, reconcile the request, current instructions, target
revision, pending edits and nearest decision record. Never invent prior consent.
If the target changed, [requalify affected evidence](verification.md#qualify-the-evidence)
before the first dependent step. A passing result on another branch does not
establish that a newly required caller was covered.
If the feature owner moved, repair the link where authorized. If the rule
changed, revisit the examples and dependent callers before trusting old results.
Treat an uncertain external write as pending until checked at its destination.

## What earns a separate decision record

Record it when the reasoning is not recoverable from the code:

- A choice between viable options, and why this one.
- A constraint not visible from any single file.
- A rejected approach and what ruled it out — the one most needed and least written.
- A confirmed project convention, not a one-off instruction or personal preference.

Do not record what the repo already says: code structure, git history, the project's docs. Asked to
remember something already there, record what was non-obvious about it instead.

## Shape

- One fact per entry: what was decided, **why**, and what it rules out.
- Absolute dates — "last week" is meaningless in six months.
- Link related records. Keep links resolvable; label outstanding questions explicitly.
- **Deferred work carries a date, a reason, and what brings it back** — "when a second channel
  exists". Age alone does not reopen a deferral. Confirm that its trigger occurred.

## Recalled records are stale by default

- Before acting on a record that names a file, function or flag, **verify it still exists.**
- Correct factual errors. Mark once-valid choices superseded and link their
  replacements; do not silently erase the rationale or weaken a violated rule.
