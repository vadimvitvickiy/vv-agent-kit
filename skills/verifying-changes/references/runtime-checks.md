# Performance, load and recovery

Use the project's normal tools. Define the decision the measurement supports
before running it. Prefer an isolated representative environment. Do not generate
production load or inject production failures without explicit authorization.

## Compare like with like

- Pin baseline and candidate revisions, build mode, device or hardware, data,
  cache state, warm-up and workload. Repeat under comparable conditions.
- Measure the affected user path, not just its fastest component. Choose useful
  measures such as frame time, peak memory, tail latency or time to drain.
- Report sample size and variation. Separate errors from successful latency.
  Do not infer a reliable tail from a handful of samples. Without a target,
  report the observed comparison, not a budget pass. Note resource trade-offs.

## When demand matters

- Define traffic mix, rate, concurrency, duration, resource limits, abort
  thresholds and cleanup before launch. Use authorized test data and targets.
- Match arrivals to reality. Clients that wait for each response send less work
  as latency grows. If real demand keeps arriving, measure offered, started,
  dropped and completed work. Check generator limits before blaming the app.
- Exercise expected demand, a bounded peak and recovery. Watch throughput,
  errors, saturation and backlog. Verify correctness during and after load.
- Return to normal traffic. Measure time to recover and check for retained
  resources, lost writes and duplicate effects. Clean up even after aborting.

Example: after reconnecting queued clients, compare attempts per operation and
queue drainage with baseline. A slow dependency can delay correct deliveries;
a retry loop can overload it. Inspect correlated timings, then vary one cause
and replay. Report correctness, timing and recovery separately.

<!-- Generated from framework/; edit the source, not this file. -->
