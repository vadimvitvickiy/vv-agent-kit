---
name: vvkit-swift-swift-logging
description: "Use when adding or reviewing logging in Swift code with os.Logger or an equivalent logging facade."
---

# Swift logging

**REQUIRED BACKGROUND:** `$vvkit-writing-logs` — placement, levels and what not to log. This covers
only the Swift specifics.

## Codex runtime

Load referenced skills by reading their SKILL.md. Surveyor, reviewer and runner
skills are role instructions, not registered agent types or enforced tool allowlists.
Use a generic subagent only when delegation is available and permitted; otherwise
perform the role inline. Follow the active session's model, context and permission
rules. User authorization takes precedence over imported workflow approval gates.
Claude hooks and plugin commands are not active in this package. Existing
`.claude/context/` paths refer to project documents, not Codex configuration.

## Declaring a logger

One `Logger` per type, with subsystem and category:

```swift
import OSLog

private let log = Logger(subsystem: "com.example.app", category: "ExampleService")
```

- Subsystem: the bundle identifier, constant across the module.
- Category: the 3am filter — reuse the one the file already declares.

## Privacy annotations

Dynamic strings and numeric values can have different defaults. Make the
intended visibility explicit. Here `attempt` is a bounded retry ordinal:

```swift
log.debug("retry attempt=\(attempt, privacy: .public)")
log.error("queue update failed")
```

- Use `.public` only for fields known to be safe in collected diagnostics.
  A numeric account identifier is not safe just because it is numeric.
- `.private` and `.sensitive` are display controls, not permission to log
  credentials, email addresses, model descriptions or arbitrary error text.
- For latency, use the project's signpost intervals where supported. Pair
  start and end for the same operation on success, error and cancellation;
  verify the interval in Instruments, including overlapping work.

## Levels

- Use `notice` for important lifecycle events needed outside live debugging.
  Use `fault` for serious internal failures, not ordinary network errors.
- Do not assume `debug` or `info` survives in a collected report. Verify on
  the target OS and collection configuration, not just the live console.

## Availability

`Logger` needs iOS 14 / macOS 11; below that, `os_log`. Put the `#available` check in one small
facade, not at every call site.

## Checklist

- [ ] Every interpolation has a considered privacy annotation
- [ ] Signals needed in a bug report survive the intended collection path
