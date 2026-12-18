# Feed and article reading

An **edition** is the ordered articles and credits from one complete refresh.
The current starter shows sample content; the following is the target contract.

- Open the last edition immediately, including after screen recreation. A
  reader can open the full text offline. The fake store lasts for the session;
  process restart is outside the requirement.
- Publish only after both requests succeed. On either failure preserve the
  prior edition. Without one, show unavailability, not an empty edition.
- A successful empty edition replaces earlier content. Preserve editorial
  order. A successful directory missing an author means credit “Staff”.

## Evidence and history

Initial offline-first requirement: a network interruption must not cost the
reader a previously available edition. The storage boundary is intentional;
see [project architecture](../ARCHITECTURE.md). The starter's
[API check](../ReaderTests/FakeAPITests.swift) covers a directory outage only.
Feature verification is pending implementation.
