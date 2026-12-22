# How to extend {{PROJECT_OR_COMPONENT}}

Keep only consequential decisions for this scope. Link existing authority
instead of duplicating it. Optional private outline only; keep outside the checkout.

## Approved direction for new work

For {{KIND_OF_CHANGE}}, {{OWNER}} is responsible for {{DECISION}} because
{{REASON}}. It may depend on {{ALLOWED_CAPABILITY}}, not {{PROHIBITED_EDGE}}.
Verify with {{CHECK}}. See [decision or example]({{RELATIVE_PATH}}).

## A representative change

Show where an input becomes a decision, which owner changes state, and what
callers observe on success and failure. Identify the source of truth, where
collaborators are supplied, lifetimes and concurrency constraints when relevant.
Name the observation that would distinguish an incorrect implementation.

## Compatibility and operational constraints

Which contracts, persisted identifiers, generated artifacts or external
consumers must be protected? Explain the consequence of breaking them and
link the actual generation, verification and diagnostic procedures.

## Exceptions and evolution

What existing example must not be copied? Distinguish approved exceptions
and their limits from known debt. Say when to adapt a legacy boundary, what
must remain compatible and who can approve a departure.

## Open decisions, not rules

Which choice remains unsettled, who can resolve it and what depends on it?
