# Contributing to vvkit

Read [START](START.md) as a user first. Change the narrowest owner:

- `framework/`: transferable engineering decisions. The methodology selects
  the deliverable, a workflow connects decisions and a discipline answers a
  specific question. Link rather than duplicating policy.
- `stacks/`: platform guidance, scripts and support code. Preserve the project's
  authority over dependency direction, approvals and available tools.
- `templates/`: optional examples for private notes outside the product. Do not prescribe a
  particular product structure or copy private project facts into examples.
- `integrations/`: optional delivery only. Keep engineering rules in the
  framework. For shipped content changes update `VERSION` in
  `integrations/package.py` and run `python3 tests/standing-instructions.py`.
  Do not commit generated packages or trust settings.
- `docs/`: supporting evidence and design history, not runtime instructions.

## Generalize from evidence

Before promoting a case to shared guidance, name the guarantee it protects
and try a different product or execution model. Would the same obligation
still follow? Keep the decision in the framework, conditional techniques in
references, platform mechanisms in stacks and product rules with their owner.
Label examples by the condition that makes them useful. A successful fixture
alone establishes neither a universal procedure nor a numerical threshold.

## Checks

For [evaluation tooling](tests/evaluations/README.md), run `python3 -m unittest discover -s tests/evaluations`. Keep live model comparisons separate from CI.

Run `./scripts/validate.sh` for Markdown links and reachable framework sources.
After validator changes run `./scripts/validate.sh tests/fixtures` and confirm
exit 1 with ten violations. For runner changes use `bash tests/swift-script-summary.sh`
and `bash tests/go-script-summary.sh` as applicable. Run ShellCheck on modified
shell scripts. Check the actual route through the guidance for the intended task;
working links alone do not establish that the advice is correct.

Report what changed, what ran, remaining gaps and review status. Follow the
[development loop](AGENTS.md#development-loop). Never include local product
copies, build logs, credentials or personal settings in a contribution.
