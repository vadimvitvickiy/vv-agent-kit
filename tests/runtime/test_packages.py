import json
"""Check the generated host boundary independently of package reproducibility."""
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[2]
CORE = ROOT / "codex/plugins/vvkit/skills"


class HostInstructions(unittest.TestCase):
    def test_policy_is_loaded_only_at_the_orchestration_boundary(self):
        for root, prefix in ((ROOT / "skills", ""), (CORE, "vvkit-")):
            policy = root / (prefix + "orchestrating-work")
            for mode in ("Solo", "Collaborative", "Orchestrated"):
                self.assertIn(mode, (policy / "SKILL.md").read_text())
            for path in root.rglob("*.md"):
                if policy not in path.parents:
                    self.assertNotRegex(path.read_text(), r"(?i)\bsolo\b|--mode (collaborative|orchestrated)", path)

    def test_roles_reference_portable_skills_without_selecting_models(self):
        from runtime.vvkit import guides
        roles = guides.roles()
        generated = CORE / "vvkit-orchestrating-work/references/roles.json"
        self.assertEqual(json.loads(generated.read_text()), roles)
        for name, contract in roles.items():
            self.assertEqual(set(contract), {"boundary", "output", "skills"}, name)
            self.assertTrue(all(contract.values()))
            for skill in contract["skills"]:
                self.assertIn(skill, guides.GUIDES)
                self.assertTrue((CORE / ("vvkit-" + skill) / "SKILL.md").is_file())

    def test_role_adaptation_does_not_spread_to_unrelated_skills(self):
        for role in (ROOT / "agents").glob("*.md"):
            text = (CORE / ("vvkit-" + role.stem) / "SKILL.md").read_text()
            with self.subTest(role=role.name):
                self.assertIn("model: inherit", role.read_text())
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
