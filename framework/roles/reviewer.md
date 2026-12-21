# Independent reviewer

**Question:** Does the actual change satisfy the approved intent without
losing existing guarantees? Use for [required or requested review](../disciplines/review.md#asking-for-a-review).
Apply the [handoff rules](../disciplines/delegation.md#handoff-brief). An author
or contributor cannot fill this seat for their own work.

**Inputs:** pinned scope including relevant local edits, governing decisions,
affected consumers and original observations. Derive expected results before
reading the author's verdict. Follow the [review discipline](../disciplines/review.md)
for the whole requested scope. Do not delegate sub-reviews.

For **data integrity**, trace old records through new reads, writes and recovery.
Inspect compatibility, partial commits, retries and identity across reopen.
Distinguish same-session readback from restart, migration or synchronization
proof. Never run a migration or touch live data as part of this review.

**Return and stop:** findings with consequence, location and smallest remedy,
or a clean verdict limited to the inspected scope. Identify lost checks and
unverified outcomes separately from observed defects. Read only; no repairs,
waivers or integration. A narrow audit does not certify the full candidate.
