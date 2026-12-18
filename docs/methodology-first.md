# Methodology-first delivery plan

The eight-point pass and [review corrections](framework/independent-review.md)
are the baseline. This change addresses a different question: can a reader
use and maintain the engineering method independently of how hosts find it?

## Decisions and acceptance

1. **Start from intent.** A plain Markdown entry must map the requested result
   to the first unresolved decision and a stopping point. Preserve authority,
   scope and the meaning of evidence across transitions. No plugin discovery.
2. **Make the method the source.** Keep one development loop. Vary entry,
   prerequisites and feedback for features, defects, refactors, performance
   and interrupted work. Standalone analysis and review must not enter the
   implementation loop. Separate specialty knowledge from triggers.
3. **Project to hosts.** Keep existing public skill names. Generate equivalent
   native bodies and references from the neutral files. No runtime, host
   settings, model choice, parallel editable copies or new user commands.
4. **Review the seams.** Trace a small correction, a structural change, a
   read-only investigation and a resumed side effect from Markdown. Check
   broken links and stale generated output fail before release. This is a
   source and delivery check, not a practical product evaluation.

## Why this shape

[Agent Skills](https://agentskills.io/specification) describes discovery and
packaging. It does not decide when a change is safe to extend. [Diátaxis](https://diataxis.fr/)
separates needs such as taking action and looking up details. Use that distinction
for the entry, decision paths and optional references, not as a required folder
taxonomy. [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents)
favors simple composition. The prior review found no case for an execution engine.
A separate complete procedure per task would duplicate the shared development
loop. A single handbook would require loading unrelated specialties. Neither is
necessary to make the sources independent of triggers.

Host-specific skill authoring, optional roles, commands, hooks and platform
examples stay at the delivery edge. Stack knowledge is not a prerequisite for
reading the shared method. See [project adoption](project-adoption.md) for the later onboarding workflow.

## Adapter contract

- Start at [START.md](../START.md). `framework/` is ordinary linked Markdown;
  its entry is [methodology.md](../framework/methodology.md). Use relative
  `[label](path.md)` links to other framework files. Only follow the link that
  answers the current question. Do not copy the development loop into a guide.
- Edit the method, workflow or discipline there. Keep deeper material in
  `framework/references/`. Put stable public names, discovery descriptions and
  optional host capabilities in [the adapter map](../adapters/skills.json).
  A reference is packaged beside each owner that uses it. Its copies are outputs.
- `python3 scripts/build-codex.py` projects those sources into native skills
  before building Codex. The development entry combines the method and change
  workflow. Other entries carry the shared `**Scope:**` paragraph and their mapped discipline or workflow. Link labels survive projection.
  Files marked generated are not editing targets. The kit-authoring skill,
  host-specific references, role definitions, commands and stack packages are
  separate sources. A user reading Markdown needs none of the build tools.
- `python3 scripts/build-codex.py --check` checks the source graph and native
  output before comparing Codex packages in a temporary directory. An orphan,
  unresolved local guide or divergent copy is a release error. To retire an
  adapter, remove its marked outputs deliberately and update consumers first.

## Implementation review

Implemented in core 0.53.0. The portable entry reaches 21 framework files by
local Markdown links without skill names, metadata or plugins. The guide for
executing plans returns to the shared loop instead of defining a second one.
All 19 root discovery names and 37 packaged names remain available.

A fresh reader traced correction, dependent feature, investigation and uncertain
retry without a host. The review found two direct-entry gaps: verification could
lead to repair and auditing to edits or delegation. Both guides now limit those
actions explicitly. Both distributions also carry the same authority paragraph
from the method at each generated entry. Checks confirmed propagation; a
throwaway checkout rejected a broken source link and a stale native entry.
This review is not approval of a default-branch merge or evidence of live model
performance on a product.
