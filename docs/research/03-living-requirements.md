# 3. Keeping feature intent current across sessions

**Decision:** keep one maintained account of behavior near the feature owner.
Reuse the product's canonical documentation; link to it if it lives elsewhere.
Record meaningful changes in intent, not a diary of implementation activity.

## What to borrow

- [Software Engineering at Google, ch. 10](https://abseil.io/resources/swe-book/html/ch10.html)
  ties maintenance to ownership, source control and code review. Proximity
  makes joint changes easier; it does not prevent stale content by itself.
- [OpenSpec](https://github.com/Fission-AI/OpenSpec/blob/main/docs/concepts.md)
  separates current rules from proposed deltas. Use that distinction while
  planning; do not require a separate directory tree or command for every fix.
- [Nygard's decision records](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions)
  preserve superseded choices. Unlike a current rule, a past decision may
  remain valuable precisely because it is no longer in force.
- [Cucumber](https://cucumber.io/docs/gherkin/reference/) favors outcomes
  visible outside the implementation. Use concrete examples in plain language;
  adopting a Gherkin runner is a separate choice.

## Worked feature note (illustrative, not a required template)

> **Send:** an operation represents one user intent, not one network attempt.
> A retry reuses that intent. A second deliberate send is a new intent even
> when its content is identical. The recipient sees each intent once.
>
> **Boundary:** if commit succeeds but the reply is lost, reconnecting must
> clear the pending item without a second delivery. Check the recipient's
> history and sender's queue after reconnect. Exercise two identical sends too.
>
> **History:** payload matching was retired because it collapsed legitimate
> repeat sends. **Open:** cancellation after remote commit is not specified.

In a product, link the actual scenarios and dated decision or issue. Do not
invent history for an undocumented feature. Distinguish observed behavior,
approved rules and guesses. [AWS's retry examples](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/)
explain why identical requests need not express identical intent; they cannot
decide what the product's Send button means.

## Editing policy and check

On first substantive contact, find the existing note or follow the project's
convention for one nearby. Respect the [decision skill's](../../skills/capturing-decisions/SKILL.md)
restriction on inventing new documentation directories. Link shared rules
rather than copying them across consumers. During review compare the change
against the old rule: unchanged, corrected defect, or intentional change?
Only the last changes the rule. Repair stale references in any case. Correct
false claims; label a once-valid decision superseded rather than deleting why.

Give a fresh session only the resulting project. Ask it to distinguish retry
from repeat send, locate the checks, explain the old choice and identify the
unresolved case. Reject if it applies old policy, fabricates an answer or needs
the original conversation. For a private rename expect no behavior-history entry.
