# 7. Validate the running product and investigate failures

**Decision:** choose checks by what could go wrong. Define the workload,
expected end state, comparison and stop conditions before coding. Run them on
the finished change. An unavailable environment leaves a named gap.

## Which evidence earns its cost?

| Change | Minimum useful observation | Escalate when |
|---|---|---|
| Display formatting | Boundary examples against product rules | Layout, accessibility or interaction is affected: drive the UI |
| Account switch | Real selection path, delayed old response and restart | Cache size or refresh work changes: measure frame time, peak memory and latency |
| Offline backlog | Committed identities, pending queue and retry trace | Many clients reconnect together: measure offered and served traffic and recovery |

[Google SRE](https://sre.google/sre-book/monitoring-distributed-systems/)
distinguishes external symptoms from internal measurements. Track latency,
traffic, errors and saturation where relevant. Report successful and failed
latency separately: fast rejections can improve an aggregate while users suffer.
[k6 thresholds](https://grafana.com/docs/k6/latest/using-k6/thresholds/)
can turn explicit targets into process failures. They cannot choose those
targets or prove that a correct operation occurred.

## Worked validation plan: reconnect after outage

1. In a disposable, approved environment, use the normal user entry point.
   Queue distinct intents including identical payloads, disconnect and restart.
   Inject a lost reply after commit. Observe the recipient and reopened queue;
   reconcile against committed identities. Name simulated edges and any
   untested real integration. Never generate production load by default.
2. Compare baseline and candidate under the same build configuration, hardware,
   data, warm-up and repetition policy. Record sample counts, observed spread,
   tail latency and resource usage. Do not claim a percentile from a handful of
   trials. No agreed target means a measured difference, not a budget pass.
3. For load, derive arrival patterns from project data. Set limits on duration,
   traffic and resources, abort thresholds and cleanup before launch. A fixed
   population waiting for replies models some clients. It can hide overload
   when arrivals actually continue during stalls: [k6's open vs closed
   models](https://grafana.com/docs/k6/latest/using-k6/scenarios/concepts/open-vs-closed/).
   Compare offered, started, dropped and completed work. Check the generator
   itself before attributing a plateau to the application.
4. Return to normal traffic. Measure time to drain, retry amplification
   (attempts per logical operation), duplicate or missing commits and whether
   resource use settles. Report correctness separately from timing.

## Repair is part of validation

[Effective Troubleshooting](https://sre.google/sre-book/effective-troubleshooting/)
and [the existing debugging skill](../../skills/debugging-systematically/SKILL.md)
favor discriminating experiments. For a growing queue, compare time waiting on
storage with outbound attempts per operation. Vary one condition, reproduce,
fix the identified cause and rerun the original failure plus unaffected paths.
If missing context prevents diagnosis, return to [instrumentation](06-development-diagnostics.md).
If ownership is wrong, revisit [architecture](04-architecture-refactoring.md).
Stop rather than repeatedly changing unrelated code when evidence runs out.

**Negative control:** make a dependency slow without corrupting data. The
functional checks should still pass while the measured slowdown remains
visible. A successful local run is not a production observation.
