"""Check the generated host boundary independently of package reproducibility."""
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[2]
CORE = ROOT / "codex/plugins/vvkit/skills"


class HostInstructions(unittest.TestCase):
    def test_solo_survives_generation_for_each_workflow_and_role(self):
        for name in ("choosing-subagent-models", "delegating-work", "designing-changes",
                     "exploring-a-codebase", "planning-changes", "reviewing-code",
                     "reflecting-on-changes", "verifying-changes", "test-runner",
                     "architecture-surveyor", "commit-reviewer"):
            with self.subTest(skill=name):
                self.assertIn("Solo", (CORE / ("vvkit-" + name) / "SKILL.md").read_text())

    def test_role_adaptation_does_not_spread_to_unrelated_skills(self):
        for role in (ROOT / "agents").glob("*.md"):
            text = (CORE / ("vvkit-" + role.stem) / "SKILL.md").read_text()
            with self.subTest(role=role.name):
                self.assertNotRegex(text, r"(?m)^(tools|model):")
                self.assertIn("grants no tools", text)
        for name in ("writing-comments", "writing-logs", "injecting-dependencies"):
            text = (CORE / ("vvkit-" + name) / "SKILL.md").read_text()
            with self.subTest(skill=name):
                self.assertNotIn("generic subagent", text)
                self.assertNotIn("grants no tools", text)

    def test_host_references_do_not_leak_into_the_other_package(self):
        for name, file in (("delegating-work", "subagent-reference.md"),
                           ("choosing-subagent-models", "host.md")):
            with self.subTest(name=name):
                ref = Path("references") / file
                native = (ROOT / "skills" / name / ref).read_text()
                codex = (CORE / ("vvkit-" + name) / ref).read_text()
                self.assertIn("Claude Code", native)
                self.assertIn("Codex", codex)
                self.assertNotRegex(codex, r"CLAUDE_CODE_|\.claude/agents|\b(haiku|opus|sonnet)\b")
