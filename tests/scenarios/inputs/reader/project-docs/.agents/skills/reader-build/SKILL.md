---
name: reader-build
description: Use when changing Reader source layout, building the app or verifying a feature.
---

From the Reader project root, keep Swift 6 strict concurrency and iOS 18+.
After adding or moving Swift sources, regenerate with `xcodegen generate`
(or `"$XCODEGEN" generate` if configured) and inspect target membership.

List available devices with `xcrun simctl list devices available`. Run
`xcodebuild -scheme Reader -destination 'platform=iOS Simulator,id=<UDID>' -derivedDataPath .build/dd test`
with the selected device ID. Confirm the affected cases ran. For visible changes
exercise the affected path; passing model tests alone doesn't establish UI behavior.
Report any unavailable checks explicitly.
