# Local product scenarios

Track inputs and one setup script per starting structure, never the generated
projects. Run from a trusted checkout on macOS with Xcode and XcodeGen:

```sh
# Set XCODEGEN to the binary if it isn't on PATH.
run=$(tests/scenarios/scenario-a.sh) || exit 1
cd "$run/Reader"
open Reader.xcodeproj
```

Each invocation creates a unique `runs/a.XXXXXX/` with a local `Reader/` Git
repository (no remote), a copy of the current `START.md` and `framework/`,
and `REQUEST.md`. Use a fresh session rooted in **Reader**, not the kit.
Ask it to implement `../REQUEST.md` following `../START.md`. Supply the local
XcodeGen path if needed. Do not supply a solution, scoring rules or later tasks.
Keep logs and observations inside the run folder, outside the app sources.

A starts with static SwiftUI rendering, UIKit navigation and disconnected fake
endpoints. `project.yml` owns the Xcode project; regenerate after adding files.
Use `git status --short` and `git diff HEAD` inside Reader to inspect work,
including checking new files separately. Run the Reader scheme on an available
iOS 18+ simulator. To start over, invoke the script again, not a destructive
reset. Future scenarios can reuse `inputs/reader/` but should populate their
own starting layout. No agent, network request, or benchmark runs at setup.
