# Reader architecture — mandatory for product features

- Repositories own remote and local access, mapping and reconciliation. API
  and storage representations must not reach presentation. The database is a
  replaceable storage implementation, not the owner of remote response policy.
  Check that an alternate store can be supplied without rewriting consumers.
- Services coordinate repositories before business logic consumes the result.
  Expose the operation the feature needs, including partial failure semantics.
  No presenter or view may join remote responses or arbitrate storage writes.
- Presenters handle user intent and presentation behavior. Use a factory to
  produce render-ready view models. SwiftUI views render and forward actions;
  UIKit owns navigation. A layout change must not alter acquisition policy.
- Compose dependencies at the application boundary and inject them. Review a
  path from user action to rendered effect against these ownership rules.
- If cached data masks a refresh failure, retain a diagnostic distinguishing
  the failing operation and the decision to preserve content. Check it under
  controlled failure. Do not log article bodies or personal information.

These are responsibility boundaries, not one type per endpoint or screen.
