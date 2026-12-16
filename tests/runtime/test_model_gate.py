import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


HOOK = Path(__file__).resolve().parents[2] / "hooks/subagent-model-gate.sh"


@unittest.skipUnless(shutil.which("jq"), "model hook needs jq")
class ModelGate(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def launch(self, inputs, **settings):
        env = dict(PATH=os.environ["PATH"], HOME=str(self.root / "home"), **settings)
        payload = dict(tool_name="Agent", tool_input=inputs, cwd=str(self.root))
        return subprocess.run(["bash", HOOK], input=json.dumps(payload), env=env,
                              text=True, capture_output=True).returncode

    def test_existing_model_choices_do_not_require_a_new_alias(self):
        for inputs, settings in [
            ({}, {"CLAUDE_CODE_SUBAGENT_MODEL": "custom-model"}),
            ({"subagent_type": "Explore"}, {"CLAUDE_CODE_SUBAGENT_MODEL": "custom-model",
                                            "CLAUDE_CODE_SUBAGENT_MODEL_FORCE": "1"}),
            ({"model": "sonnet"}, {}),
            ({"subagent_type": "fork"}, {}),
            ({"subagent_type": "vvkit:test-runner"}, {}),
            ({}, {"KIT_SUBAGENT_MODEL_GATE": "0"}),
        ]:
            with self.subTest(inputs=inputs, settings=settings):
                self.assertEqual(self.launch(inputs, **settings), 0)

    def test_missing_model_and_malformed_input_are_distinct(self):
        self.assertEqual(self.launch({}), 2)
        for payload in [None, [], "bad", {"subagent_type": 4}]:
            with self.subTest(payload=payload):
                self.assertEqual(self.launch(payload), 0)

    def test_project_agent_overrides_user_agent_with_same_name(self):
        for base in (self.root / "home", self.root):
            agents = base / ".claude/agents"
            agents.mkdir(parents=True)
            agent = agents / "reader.md"
            agent.write_text("---\nname: reader\nmodel: inherit\n---\nRead only.")
            self.assertEqual(self.launch({"subagent_type": "reader"}), 0)
        agent.write_text("---\nname: reader\n---\nExample\n---\nmodel: sonnet\n---")
        self.assertEqual(self.launch({"subagent_type": "reader"}), 2)
