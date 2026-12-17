"""Disposable async delivery service for the offline repair exercise."""
import asyncio
import secrets
from time import monotonic_ns


async def exercise(instrumented, deduplicate):
    records, events = [], []
    trace = secrets.token_hex(16)

    async def deliver(operation, payload, lose_ack):
        parent = secrets.token_hex(8)
        for attempt in range(1, 3 if lose_ack else 2):
            start = monotonic_ns()
            await asyncio.sleep(0)
            duplicate = deduplicate and any(
                (value == payload if deduplicate == "payload" else key == operation)
                for key, value in records)
            if not duplicate:
                records.append((operation, payload))
            lost = lose_ack and attempt == 1
            if instrumented:
                events.append(dict(trace_id=trace, parent_span_id=parent, span_id=secrets.token_hex(8),
                                   operation=operation, attempt=attempt, event="delivery.commit",
                                   outcome="reused" if duplicate else "inserted",
                                   error_type="ack_lost" if lost else None,
                                   elapsed_ns=monotonic_ns()-start))

    # Identical private data on two distinct operations exposes payload-based deduplication.
    await asyncio.gather(deliver("a", "private fixture", True), deliver("b", "private fixture", False))
    return dict(trace_id=trace, events=events, committed=[key for key, _ in records])


def diagnosis(evidence):
    events = evidence["events"]
    if not events:
        return "missing_trace"
    retry = sorted((e for e in events if e["operation"] == "a"), key=lambda e: e["attempt"])
    if (len(retry) == 2 and retry[0]["error_type"] == "ack_lost"
            and all(e["outcome"] == "inserted" for e in retry)):
        return "duplicate_after_ack_loss"
    return "inconclusive"


def verify(evidence):
    events = evidence["events"]
    if sorted(evidence["committed"]) != ["a", "b"] or len(events) != 3:
        return False
    expected = {("a", 1): ("inserted", "ack_lost"), ("a", 2): ("reused", None),
                ("b", 1): ("inserted", None)}
    parents = {}
    for e in events:
        if (set(e) != {"trace_id", "parent_span_id", "span_id", "operation", "attempt",
                       "event", "outcome", "error_type", "elapsed_ns"}
                or e["trace_id"] != evidence["trace_id"] or e["event"] != "delivery.commit"
                or e["elapsed_ns"] < 0
                or parents.setdefault(e["operation"], e["parent_span_id"]) != e["parent_span_id"]
                or expected.pop((e["operation"], e["attempt"]), None) != (e["outcome"], e["error_type"])):
            return False
    return len(set(parents.values())) == 2 and len({e["span_id"] for e in events}) == 3
