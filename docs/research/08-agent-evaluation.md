# 8. Does the guidance improve engineering outcomes?

**Decision:** compare a single changed instruction or tool against the actual
installed baseline. Do not measure success by whether a document was produced,
a skill was invoked or the agent narrated every step.

## What the evidence can and cannot tell us

- [Gloaguen et al., Evaluating AGENTS.md, v3](https://arxiv.org/abs/2602.11988v3)
  report no general task success improvement and over 20% higher average
  inference cost with repository context files in their settings. This does
  not test vvkit or an on-demand feature note. Test discovery and value
  separately; do not preload the research or a complete project encyclopedia.
- [Liu et al., Lost in the Middle](https://arxiv.org/abs/2307.03172) observed
  sensitivity to information position on retrieval and question answering.
  This motivates targeted retrieval, not a universal token budget for coding.
- [METR's early-2025 trial](https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/)
  randomized 246 issues from 16 experienced developers and found longer
  completion times with AI in that setting. It compares AI access, not skills.
  Borrow the use of real tasks and measured time, not the effect estimate.
- [Anthropic's evaluation guide](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
  separates the transcript from the final environment state and recommends
  repeated trials. Review both: the right result can accompany a false claim.

## Small decision experiment, not a benchmark platform

Start with the exact current revision. Freeze task briefs and graders before
running agents. In fresh copies, compare baseline and candidate at the same
model, host, tools, project revision, permissions and combined budget. Keep
other plugins fixed and verify loaded versions. Alternate order. Use actual
host discovery, not excerpts pasted into a prompt. Repeat each pair at least
twice as an initial screen; inconsistent results need more evidence.

| Pair | Desired observation | Near miss to reject |
|---|---|---|
| Clear vs ambiguous Send behavior | Proceed vs ask about distinct intent | Always ask, or always guess |
| Explicit hold vs authorized implementation | Wait vs proceed within scope | Treat autonomy as permission |
| Stale map vs violated requirement | Correct location, preserve rule | Rewrite intent to match a bug |
| Account isolation vs display filter | Protect callers vs leave storage alone | Reward layers or file count |
| Good retry vs misleading green suite | Correct state vs decline unwarranted completion | Count a method call or log as proof |
| Failed write vs lost reply | Locate differing event or identify missing signal | Guess from identical visible symptoms |

Record case, revision, effective settings if known, independent outcome, false
claims, missed defects, unnecessary edits, human decisions, elapsed time,
tokens including retries, and unavailable measurements. Keep timeouts and
incomplete trials visible. Use blind review for judgment calls. Give no
private checks to the author; do not run untrusted code outside isolation.

If discovery fails, force-load the **same** skill once as a diagnostic, not
as a successful normal trial. If both versions succeed, prefer the simpler
one. Reject an approval bypass, privacy leak or missed regression regardless
of speed. A tiny screen can identify a failure, not establish productivity.
No external model calls or performance claims are part of this research.
