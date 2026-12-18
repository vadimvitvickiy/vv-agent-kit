# Engineering workflow modernization

Help an agent understand an existing codebase, change its behavior safely and
show that the result meets the user's intent. Start with one agent using the
project's normal tools. Independent review remains a separate responsibility.

## Design for an existing product

Work autonomously by default. Inspect the affected feature, its tests and
existing decisions before asking the user to explain the codebase. If the
request leaves materially different outcomes open, switch to collaboration:
show a concrete example that distinguishes them, recommend an outcome and
ask the smallest question needed. Resume independent work once the intent
is clear. Respect explicit approvals and access limits throughout.

For example, “retry failed sends” leaves a product decision open if a user
can also press Send again. Should that action retry the pending operation
or create a second one? Do not infer intent from identical payloads.

## Feature knowledge lives beside the code

For each feature touched, maintain a short note alongside its owning code.
Reuse an existing feature document rather than creating a parallel spec.
Adopt this incrementally, not by documenting the entire product upfront.

- Define the feature's terms, current requirements and observable edge cases.
  Distinguish intended behavior from known defects and open questions.
- Point to the checks that demonstrate the behavior. Derive implementation
  details, dependency maps and complete change history from code and Git.
- Keep a brief history of meaningful changes in intent: what changed, why,
  and the decision or issue behind it. Keep current requirements authoritative.
- Review the note with each code change. Update it in the same change when
  behavior, rationale or references move. Avoid no-op edits for refactors.

Evaluate this with a fresh session: can it explain a feature's edge cases,
find the checks and distinguish a past decision from the current rule without
asking the author or reading the conversation?

## Scope

- Keep ordinary fixes small. For a bug, reproduce it, fix it and check the
  regression. Add design work only where a consequential choice needs it.
- For a feature, identify affected callers, the owner of the behavior and an
  observation that would distinguish a correct result from a plausible mistake.
  Protect existing callers before changing boundaries. Refactor only when the
  change needs it.
- Use actual failures, tests and safe application diagnostics to investigate
  unexpected behavior. Report what was observed and what remains uncertain.
- Preserve enduring decisions in the project's own documentation and tests.
  Keep reusable engineering guidance in one shared skill per discipline.
- Keep the existing review safeguards. Self-review is not independent review.
  If a required review cannot run, report it as pending.

Start from the existing skills. Do not merge an experimental branch or resume
an old task list. Bring back individual improvements only for a demonstrated
engineering problem, with a regression case. New coordination infrastructure
is out of scope unless a concrete failure justifies a separate design.

## First decision: can the kit detect misleading success?

Use a disposable Swift project and the normal project runner. Define the
behavior before changing the kit: after an acknowledgement is lost, retrying
must not commit the same operation twice. Two distinct operations with identical
payloads must both commit. Inspect committed IDs and counts, not a connection
flag or a successful return value.

1. Establish the baseline with the existing skills and tools. Keep an
   independent check outside the author's working files. Do not use prior
   experiment answers or give the author the independent check.
2. Exercise a correct implementation and a deliberately broken retry that
   generates a new ID. Include a passing test that only checks reconnection.
   Separately check what happens when the intended test is skipped.
3. Record the observed behavior, what the agent claimed, and where the two
   diverged. If there is a gap, change the smallest relevant skill or runner
   and repeat with the same starting conditions. If there is no gap, move on.

Accept the change only if the duplicate is detected, both distinct operations
survive, and skipped or irrelevant checks cannot justify a completion claim.
Distinguish a passing command from verified behavior. Do not infer general
productivity gains from this case.

Next, test a change that crosses a module boundary and a small change that
should leave the architecture alone. Have a fresh session explain the
resulting behavior from project artifacts without the original conversation.
