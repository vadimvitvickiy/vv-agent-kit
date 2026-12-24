# Local product scenarios

Track inputs and one setup script per starting structure, never the generated
projects. Run from a trusted checkout on macOS with Xcode and Tuist supporting
`generate --cache-profile` (tested with 4.220.1):

```sh
# Set TUIST to the binary if it isn't on PATH.
run=$(tests/scenarios/scenario-a.sh) || exit 1
cd "$run/Reader"
open Reader.xcworkspace
```

Each invocation creates a unique temporary `reader-a.XXXXXX/` outside the checkout with a local `Reader/` Git
repository (no remote), a validated standalone `kit/` export, `bundle.json` with revision, version and content hash,
and `REQUEST.md`. Use a fresh session rooted in **Reader**, not the kit.
Ask it to implement `../REQUEST.md` following `../kit/START.md`. Supply the local
Tuist path if needed. Do not supply a solution, scoring rules or later tasks.
Keep logs and observations inside the run folder, outside the app sources.

A starts with static SwiftUI rendering, UIKit navigation and disconnected fake
endpoints. `Project.swift` owns the workspace; run `tuist generate --no-open --cache-profile none` after adding files.
Use `git status --short` and `git diff HEAD` inside Reader to inspect work,
including checking new files separately. Run the Reader scheme on an available
iOS 18+ simulator. To start over, invoke the script again, not a destructive
reset. Future scenarios can reuse `inputs/reader/` but should populate their
own starting layout. Setup does not launch an agent or benchmark. Keep runs private and move any needed later out of temporary storage.

## A2: evolve an existing A solution

```sh
next=$(tests/scenarios/scenario-a2.sh "$run") || exit 1
cd "$next/Reader"
```

Run from the kit root after A is finished, passing the **run directory** (not
its Reader subdirectory). Use a trusted local input. A2 accepts both Tuist and earlier XcodeGen baselines and snapshots the current
app working files, including untracked sources, not just HEAD. It omits ignored
build output, the prior Git history and all prior run logs. It uses today's
framework, so note both the source run and kit revision when comparing trials.
Give a new session the same instructions as A, pointing to its own request.
A2 exercises offline saved copies and independently corrected author credits.
The prior solution is local, not bundled: a clean A starter is not an A solution.

## A with a project contract

`tests/scenarios/scenario-a.sh --documented` adds only the Reader project's
entry, local build procedure, binding architecture rules and initial feature document to the same
baseline. Have the agent read `Reader/AGENTS.md` from the generated run
alongside `kit/START.md` and `REQUEST.md`. This variant evaluates following
project policy, not discovering an architecture unaided. A2 carries these
tracked documents forward. Plain A remains unchanged.
