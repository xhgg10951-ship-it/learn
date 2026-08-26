from __future__ import annotations

import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILLS_ROOT = ROOT / ".agents" / "skills"
EXPECTED_SKILLS = {
    "learn-start",
    "learn-explain",
    "learn-practice",
    "learn-review",
    "learn-hub",
}


def skill_text(name: str) -> str:
    return (SKILLS_ROOT / name / "SKILL.md").read_text(encoding="utf-8")


class SkillGroundingContractTests(unittest.TestCase):
    def test_upgrade_keeps_exactly_the_five_existing_skills(self) -> None:
        actual = {
            path.parent.name for path in SKILLS_ROOT.glob("*/SKILL.md")
        }
        self.assertEqual(actual, EXPECTED_SKILLS)

    def test_every_skill_loads_shared_source_contracts(self) -> None:
        for name in EXPECTED_SKILLS:
            with self.subTest(skill=name):
                text = skill_text(name)
                self.assertIn("V0.6.3-alpha", text)
                self.assertIn("../../../shared/SOURCE_GROUNDING.md", text)
                self.assertIn("../../../shared/SOURCE_SCHEMA.md", text)

    def test_start_registers_sources_before_persistent_survey_results(self) -> None:
        text = skill_text("learn-start")
        self.assertLess(text.index("### 2. Source Verification"), text.index("### 3. Conceptual Preload"))
        self.assertIn("source_data.py register --checked", text)
        self.assertIn("source_ids", text)
        self.assertIn("不是完整研究任务", text)

    def test_explain_uses_targeted_retrieval_and_verifies_note(self) -> None:
        text = skill_text("learn-explain")
        self.assertIn(
            "Position → Scope → Targeted Source Retrieval → Explain → Note → Verify",
            text,
        )
        self.assertIn("source_data.py verify", text)
        self.assertIn("Source changed", text)
        self.assertIn("Outside verified sources", text)

    def test_practice_keeps_runtime_evidence_as_pass_gate(self) -> None:
        text = skill_text("learn-practice")
        self.assertIn("不能证明用户实现已经通过", text)
        self.assertIn("运行直接相关命令/测试", text)
        self.assertIn("不能把未核验知识自动标成 `verified`", text)

    def test_review_pauses_unverifiable_knowledge_without_rescheduling(self) -> None:
        text = skill_text("learn-review")
        self.assertIn("## Grounding Preflight", text)
        self.assertIn("不考 Source 名称", text)
        self.assertIn("不改其 review schedule", text)
        self.assertIn("原样保留", text)

    def test_hub_only_reports_lightweight_source_health(self) -> None:
        text = skill_text("learn-hub")
        self.assertIn("不要预读所有 Notes 或 Source 正文", text)
        self.assertIn("Needs Refresh", text)
        self.assertIn("不变成 Dashboard", text)

    def test_shared_schemas_separate_evidence_and_synthesis(self) -> None:
        principles = (ROOT / "shared" / "PRINCIPLES.md").read_text(encoding="utf-8")
        state_schema = (ROOT / "shared" / "STATE_SCHEMA.md").read_text(encoding="utf-8")
        note_schema = (ROOT / "shared" / "NOTE_SCHEMA.md").read_text(encoding="utf-8")
        self.assertIn("Source 是证据，Note 是基于证据形成的可教学综合", principles)
        self.assertIn('"status": "unverified"', state_schema)
        self.assertIn("Source Changed", note_schema)
        self.assertIn("source_data.py verify", note_schema)


if __name__ == "__main__":
    unittest.main()
