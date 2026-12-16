import asyncio
import json
import unittest

from runtime.vvkit.opencode import exchange
from runtime.vvkit.profiles import RateLimited


class Peer:
    def __init__(self, fault=None):
        self.reader = asyncio.StreamReader()
        self.fault = fault
        self.prompted = False
        self.options = {}

    def send(self, obj):
        self.reader.feed_data((json.dumps(dict(obj, jsonrpc="2.0")) + "\n").encode())

    def write(self, data):
        msg = json.loads(data)
        method = msg.get("method")
        if not method:
            return
        if method == "initialize":
            result = {"protocolVersion": 1}
        elif method == "session/new":
            result = {"sessionId": "s"}
        elif method == "session/set_config_option":
            key = msg["params"]["configId"]
            value = "unexpected" if self.fault == key else msg["params"]["value"]
            self.options[key] = value
            if self.fault == "reset" and key == "model":
                self.options.clear()
                self.options[key] = value
            result = {"configOptions": [{"id": k, "currentValue": v}
                                        for k, v in self.options.items()]}
        elif method == "session/prompt":
            self.prompted = True
            if self.fault == "timeout":
                return
            if self.fault == "quota":
                self.send({"id": msg["id"], "error": {"code": -32603, "data": {
                    "status": 429, "errorName": "provider.free-limit", "retryAfterMs": 4052000}}})
                return
            if self.fault == "permission":
                self.send({"id": 54, "method": "session/request_permission", "params": {}})
            if self.fault == "tool":
                self.update({"sessionUpdate": "tool_call_update", "status": "failed"})
            if self.fault == "oversized":
                for _ in range(32):
                    self.update({"sessionUpdate": "agent_thought_chunk", "text": "a" * 32768})
            for part in ['{"line":5,', '"date":"2026-01-12"}']:
                self.update({"sessionUpdate": "agent_message_chunk",
                             "content": {"type": "text", "text": part}})
            result = {"stopReason": "cancelled" if self.fault == "cancel" else "end_turn"}
        else:
            raise AssertionError(method)
        self.send({"id": msg["id"], "result": result})

    def update(self, update):
        self.send({"method": "session/update", "params": {"sessionId": "s", "update": update}})


class AdapterTests(unittest.IsolatedAsyncioTestCase):
    async def test_limit_counts_all_events_even_when_answer_is_small(self):
        peer = Peer("oversized")
        with self.assertRaisesRegex(RuntimeError, "stdout limit"):
            await exchange(peer.reader, peer, "/tmp", "provider/model", "question")

    async def test_chunks(self):
        peer = Peer()
        result = await exchange(peer.reader, peer, "/tmp", "provider/model", "question")
        self.assertEqual(result, {"line": 5, "date": "2026-01-12"})

    async def test_refuse_unsafe_sessions_and_incomplete_results(self):
        for fault in ("model", "mode", "reset", "permission", "tool", "cancel"):
            with self.subTest(fault=fault):
                peer = Peer(fault)
                with self.assertRaises(RuntimeError):
                    await exchange(peer.reader, peer, "/tmp", "provider/model", "question")
                if fault in ("model", "mode", "reset"):
                    self.assertFalse(peer.prompted)

    async def test_stalled_peer(self):
        peer = Peer("timeout")
        with self.assertRaises(asyncio.TimeoutError):
            await asyncio.wait_for(exchange(peer.reader, peer, "/tmp", "p/m", "question"), 0.1)

    async def test_rate_limit_has_an_actionable_retry_delay(self):
        peer = Peer("quota")
        with self.assertRaises(RateLimited) as raised:
            await exchange(peer.reader, peer, "/tmp", "p/m", "question")
        self.assertEqual(raised.exception.retry_ms, 4052000)
