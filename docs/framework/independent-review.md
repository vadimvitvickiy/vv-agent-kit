# Independent architecture review — 983e00c

**Original verdict: keep the architecture, block release. All 12 findings subsequently closed in re-review (see below).** Four independent
read-only sessions of the same model inspected separate exports of the same
consumer files. No design notes, conversation, git history or other reports
were supplied. The fresh adopter began at `START.md`. The author checked all
findings against the actual source. These are static counterexamples, not
observed production failures, cross-model evidence or approval of a merge diff.
Line numbers below refer to the reviewed revision, not later fixes.

## Design decision

The fresh reader found the small correction, ambiguous feature, resume and
review paths without a plugin. The architect found distinct owners: request
for scope, workflow for progression, specialist for local decisions. Keep one
workflow source. Moving it to a new directory or adding a dispatcher would not
resolve any identified failure. The common problem is a handoff losing the
original scope, authority or evidence. Audit those properties at the receiving
end, not by adding a second checklist at startup.

## Release blockers

1. **Architect — review bypass.** `commands/merge.md:21,56–65` lets
   `--no-verify` skip independent review along with test execution. Move review
   out of the skippable step; no flag should waive required review or project
   checks. Also state the rule at `skills/committing-changes/SKILL.md:73–81`
   so a direct entry cannot lose it.
2. **Architect — wrong tree.** `commands/merge.md:25–27,58–60,77–79`
   leaves unstaged work in place, verifies it, then integrates only commits.
   An uncommitted fix can mask a defect. Require clean inputs or an isolated
   checkout. Pin and recheck both tips and the verified tree before integration;
   stop on movement without disturbing unrelated work.
3. **Specialist — false pass.** `skills/delegating-work/SKILL.md:62–63`
   accepts a runner exit code even though `agents/test-runner.md:58–59`
   warns that zero selected cases can exit successfully. Require the intended
   scope, successful execution, nonempty actual passes and no failures. Missing
   evidence means unverified, not green.
4. **Engineer — wrong scheme.** `plugins/swift/templates/scripts/test.sh:104–126`
   selects the newest `App_*.xctestrun`, which can belong to `App_Integration`.
   Verify exact ownership or use scheme-based execution. A passing marker for
   the wrong suite cannot establish success.

## Engineering corrections before product evaluation

5. **Architect — review range.** `agents/commit-reviewer.md:20–32` replaces
   an explicit upper endpoint with HEAD and can require an unrelated upstream.
   Preserve A and B when reviewing A..B; a later fix must not hide a defect at B.
6. **Adopter — author versus reader.** `skills/reviewing-code/SKILL.md:13–15,73`
   leads to `skills/writing-tests/SKILL.md:97–102`, which requires mutation.
   Limit active checks to authorized authors. A reviewer reports missing proof.
7. **Adopter — regression isolation.** `skills/writing-tests/SKILL.md:45–47`
   prescribes stashing the fix. That can remove the new test too. Preserve
   the test and unrelated edits; isolate only the fix or report the gap.
8. **Engineer — explicit device ignored.** `plugins/swift/templates/scripts/lib/common.sh:105–109,152–170`
   can choose an unrelated warm simulator over a pinned cold one. Resolve
   explicit names strictly; rank fallbacks only for preferences.
9. **Engineer — false preservation.** `plugins/swift/templates/scripts/test.sh:151–158`
   announces successful archiving despite failed copies. Check each operation,
   report what survived and preserve the original failure status.

## Smaller adapter and reporting corrections

10. **Specialist — resume.** `hooks/hooks.json:5–15` omits `resume` from
    the Claude session matcher. Include it for fresh state and routing. Do not
    make resumption depend on a hook.
11. **Specialist — optional Swift helpers.** `plugins/swift/skills/swift-testing/references/concurrency.md:51–60`
    assumes mandatory copying and a source checkout. Codex ships the helpers
    under `vvkit-swift-xcode-builds/assets/templates/testsupport/`. Name the
    appropriate location, require authorization and verify target membership.
12. **Adopter — clean verdict.** `skills/reviewing-code/SKILL.md:82–89,107–110`
    demands scope limits but allows only one clean line and verdict. Permit
    the limits on clean reviews too.

## Disposition

All findings open at the reviewed revision. Fix in source, regenerate affected
adapters, then request focused independent re-review of the affected paths.
Do not treat this architecture review as approval of later changes. No product
trial, model ranking, new runtime or repository restructure is justified here.

## Focused re-review — core 0.52.1 / Swift 0.16.4

**Closed: 1–12.** The first correction (`53ed152`) left two upstream
conflicts: the review requester could still substitute HEAD, and direct
integration checked tips too late. Both paths now preserve the same scope and
pre-integration checks as their counterparts. The Swift runner selects a scheme
directly, honors explicit devices and reports diagnostic archival per artifact.
Only optional pre-merge testing may be skipped, never required review.

A fresh read-only reviewer checked all twelve corrections in the revised source
and generated instructions. Focused runner fixtures checked overlapping scheme
names, device pinning and failed archiving. This is neither a live Xcode product
run nor approval of every commit on the branch. Default-branch integration still
requires authorization and review of the actual integration candidate.
