# vvkit engineering

This package supplies the shared software engineering methodology on session start, with short activation reminders on prompt and child starts. It requires Python 3 and permission to run the reviewed hook. It reads the packaged methodology locally, without reading project files, logging prompts, making network requests or changing permissions. On session start it checks working-directory and private consent metadata. Only an opted-in notebook path is supplied, never its contents. The target project's own instructions still apply. Use the bundled `START.md` entry manually if automatic delivery is unavailable.

If this export includes `writing-swift-tests`, that optional skill points to
`framework/disciplines/testing.md` and `stacks/swift/README.md`.
Both are also available without the skill.
