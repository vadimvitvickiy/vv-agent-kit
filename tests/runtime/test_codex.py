import json
import subprocess
import unittest
from unittest.mock import patch

from runtime.vvkit import codex


def stream(*events):
    return "\n".join(json.dumps(event) for event in events)


START = {"type": "thread.started", "thread_id": "t"}
TURN = {"type": "turn.started"}
ANSWER = {"type": "item.completed", "item": {
    "type": "agent_message", "text": '{"line":5,"date":"2026-01-12"}'}}
END = {"type": "turn.completed"}


class CodexTests(unittest.TestCase):
    def test_accept_one_complete_text_turn(self):
        self.assertEqual(codex.decode(stream(START, TURN, ANSWER, END)),
                         {"line": 5, "date": "2026-01-12"})

    def test_reject_partial_ambiguous_and_tool_results(self):
        for events in [(START, TURN, ANSWER), (START, TURN, END),
                       (START, TURN, ANSWER, ANSWER, END),
                       (START, TURN, ANSWER, END, {"type": "error"}),
                       (START, TURN, {"type": "turn.failed"}, ANSWER, END),
                       (START, TURN, {"type": "item.started",
                                      "item": {"type": "command_execution"}}, ANSWER, END)]:
            with self.subTest(events=events), self.assertRaises(RuntimeError):
                codex.decode(stream(*events))

    def test_failed_process_cannot_return_a_verdict(self):
        for fault in (subprocess.TimeoutExpired("codex", 90), subprocess.CalledProcessError(1, "codex")):
            with self.subTest(fault=fault), patch("subprocess.run", side_effect=fault):
                with self.assertRaises((TimeoutError, RuntimeError)):
                    codex.run_worker("question", "openai/test")
