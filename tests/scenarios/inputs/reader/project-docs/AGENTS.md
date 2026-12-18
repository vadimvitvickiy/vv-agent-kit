# Fieldnotes Reader

The [architecture rules](ARCHITECTURE.md) are binding for all application
changes. If the task conflicts, obtain project-owner approval before departing
from them. Do not weaken the rules to fit an implementation.

Read [Feed and article reading](Reader/Feed.md) before changing that feature.
Each new feature needs its own Markdown document by its owning Swift sources.
Link it here. Maintain intent, definitions, edge cases, checks and meaningful
requirement history in the same change. Reuse accurate docs without churn.

For source layout, build or validation work follow the
[Reader build skill](.agents/skills/reader-build/SKILL.md).
Do not add production dependencies for simulated data.
