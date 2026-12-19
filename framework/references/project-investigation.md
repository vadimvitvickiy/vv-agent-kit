# Investigate a product before proposing rules

Start with the product and scope in the request. Read applicable instructions,
existing decisions and the owners' documentation. Check what is actually built,
shipped and consumed. Distinguish a working example, generated copy or test
fixture from the product. For multiple products narrow the claim to the one
investigated. Do not install dependencies or run side-effecting commands to
complete a profile.

## Reconstruct the architecture

1. Follow one important operation from its entry to its observable effect.
   Identify the participants, who owns each consequential decision, what
   crosses each boundary and what must remain true for callers. Check actual
   wiring, including switches that change the active path. Note where to build,
   exercise and diagnose this operation using existing tools.
2. Before generalizing across a scope, seek a contrasting path: a different
   consumer, a failure, an exception or an older implementation. Compare the
   obligations, not names or folder shapes. If there is no comparison, state
   the limit. One example cannot establish a project-wide requirement.
3. Where the difference matters, check an approved decision, an enforced
   dependency rule, relevant checks or the change that introduced it. In Git,
   `git log -S '<symbol>' -- <path>` helps locate a change in occurrence count;
   inspect the diff and later revisions. Neither age nor repetition implies
   intent. A check proves what is enforced, not why it was chosen.
4. Return a short explanation of the path, the boundaries and the evidence
   for each consequential claim. Cite stable project locations. Separate
   intended design from observed behavior. Name the uncertainty that would
   change the recommendation; stop when further exploration would not.

For example, two callers may reach the same operation through different
boundaries. Check whether they need different guarantees before recommending
one route. If a documented restriction rules one out, report the discrepancy;
do not call it a permitted exception or rewrite the restriction. If no rule
settles it, present the alternatives and their consequences to the owner.

## Recover decisions a new contributor cannot safely infer

For initial adoption, compare the architecture people describe, the graph the
build enforces and the path that actually runs. Use a plausible next change to
find omissions. Investigate the questions that affect this product; they are
not required layers, files or a questionnaire for its owner.

| Decision | Evidence to compare |
|---|---|
| Where can a new capability live? | Public entry points, dependency edges and deployment boundaries versus actual imports and callers. Identify forbidden shortcuts and compatibility obligations. |
| How does a feature fit together? | Follow input, decisions, state changes and output through an existing feature. Which responsibilities are shared, which are local and which example is safe to extend? |
| Who owns the data? | Follow a read and a write to their sources of truth. Check transformations, competing writers, persistence, synchronization and migration guarantees where relevant. |
| How are collaborators supplied? | Compare production composition, lifetimes and substitutes in tests. Which dependencies can be shared or replaced, and at which boundary? |
| What happens outside the happy path? | Check concurrency, cancellation, failure propagation, observability and recovery against a real failure path or test. Identify consequential gaps. |
| Which direction should new work follow? | Compare conflicting implementations with accepted decisions, history and enforcement. Distinguish an intentional exception from debt or an unresolved choice. |

Look for a counterexample to each consequential inference. When an answer
varies by subsystem, narrow the rule. Where evidence runs out, state what is
unknown rather than imposing a familiar architecture. Turn findings into the
[project contract proposal](../disciplines/project-guidance.md#establish-the-engineering-contract).
