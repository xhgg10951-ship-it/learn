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

    def test_every_skill_loads_shared_source_and_guided_contracts(self) -> None:
        for name in EXPECTED_SKILLS:
            with self.subTest(skill=name):
                text = skill_text(name)
                self.assertIn("V0.6.4.4.1-alpha", text)
                self.assertIn("../../../shared/GUIDED_LEARNING.md", text)
                self.assertIn("../../../shared/SOURCE_GROUNDING.md", text)
                self.assertIn("../../../shared/SOURCE_SCHEMA.md", text)

    def test_start_registers_sources_before_persistent_survey_results(self) -> None:
        text = skill_text("learn-start")
        self.assertLess(
            text.index("Prerequisite Assessment 与 Teaching Strategy"),
            text.index("Artifact Selection"),
        )
        self.assertLess(text.index("Artifact Selection"), text.index("Prerequisite Primer"))
        self.assertLess(text.index("Prerequisite Primer"), text.index("Conceptual Preload"))
        self.assertLess(text.index("Conceptual Preload"), text.index("Minimal Learning Surface"))
        self.assertLess(
            text.index("### 9. Runtime Verification"),
            text.index("### 11. Artifact-adapted Walkthrough"),
        )
        self.assertIn("source_data.py register --checked", text)
        self.assertIn("--role evidence [--role teaching]", text)
        self.assertIn("source_ids", text)
        self.assertIn("不是完整研究任务", text)
        self.assertIn("只需要回复：继续", text)

    def test_explain_uses_targeted_retrieval_and_verifies_note(self) -> None:
        text = skill_text("learn-explain")
        self.assertIn("→ Teaching Surface Selection", text)
        self.assertIn("→ User-visible Dialogue Teaching", text)
        self.assertIn("→ Conversation Sufficiency Gate", text)
        self.assertIn("→ Cognitive Parity Gate", text)
        self.assertIn("→ Persistence Fidelity Gate", text)
        self.assertIn("source_data.py verify", text)
        self.assertIn("Tutorial Quality Gate", text)
        self.assertIn("代码阅读顺序", text)
        self.assertIn("Source changed", text)
        self.assertIn("Outside verified sources", text)

    def test_explain_forbids_off_screen_core_and_new_core_in_persistence(self) -> None:
        text = skill_text("learn-explain")
        self.assertIn("Do not save your best explanation for the Note", text)
        self.assertIn("planned_note_core_units ⊆ delivered_cognitive_units", text)
        self.assertIn("dialogue_delivered = true", text)
        self.assertIn("最多允许一次很短的 missing-core patch", text)
        self.assertIn("不能 `Discover / Expand Core Scope / Add New Major Concept", text)

    def test_guided_resources_remain_tutor_led_and_user_overridable(self) -> None:
        explain = skill_text("learn-explain")
        start = skill_text("learn-start")
        for text in (explain, start):
            self.assertIn("Teaching Surface Selection", text)
            self.assertIn("AI-native", text)
        for required in ("Before Reading", "Focus", "Ignore", "After"):
            self.assertIn(required, explain)
        self.assertIn("立即切回 AI-native", explain)
        self.assertIn("不写精确时间戳", start)

    def test_review_distinguishes_four_failure_layers(self) -> None:
        text = skill_text("learn-review")
        for kind in (
            "user_knowledge_gap",
            "dialogue_teaching_gap",
            "note_relearning_gap",
            "resource_selection_gap",
        ):
            self.assertIn(kind, text)
        self.assertIn("不把 Concept 加入 `weak_areas`", text)

    def test_hub_resume_is_explicitly_chat_agnostic(self) -> None:
        text = skill_text("learn-hub")
        self.assertIn("不得读取、寻找或依赖原聊天", text)
        self.assertIn("conversation transcript", text)
        self.assertIn("chat-agnostic resume 只依赖 `.learn`", text)

    def test_practice_keeps_runtime_evidence_as_pass_gate(self) -> None:
        text = skill_text("learn-practice")
        self.assertIn("不能证明用户实现已经通过", text)
        self.assertIn("运行直接相关命令/测试", text)
        self.assertIn("runtime_verify.py", text)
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
        self.assertIn("learning_data.py continue", text)
        self.assertIn("不重新给 A/B/C/D 菜单", text)
        self.assertIn("Needs Refresh", text)
        self.assertIn("不变成 Dashboard", text)

    def test_shared_schemas_separate_evidence_and_synthesis(self) -> None:
        principles = (ROOT / "shared" / "PRINCIPLES.md").read_text(encoding="utf-8")
        state_schema = (ROOT / "shared" / "STATE_SCHEMA.md").read_text(encoding="utf-8")
        note_schema = (ROOT / "shared" / "NOTE_SCHEMA.md").read_text(encoding="utf-8")
        self.assertIn("Evidence Source 是事实依据，Teaching Resource 是形成理解的输入", principles)
        self.assertIn('"status": "unverified"', state_schema)
        self.assertIn("Source Changed", note_schema)
        self.assertIn("source_data.py verify", note_schema)

    def test_current_user_facing_documents_name_v064(self) -> None:
        paths = [
            "README.md",
            "docs/QUICKSTART.md",
            "TEST_PROTOCOL_V0.6.4.md",
            "shared/PRINCIPLES.md",
            "shared/INDEX_SCHEMA.md",
            "shared/STATE_SCHEMA.md",
            "shared/NOTE_SCHEMA.md",
            "shared/OVERVIEW_SCHEMA.md",
            "shared/JOURNAL_SCHEMA.md",
            "shared/SOURCE_SCHEMA.md",
            "shared/SOURCE_GROUNDING.md",
            "shared/GUIDED_LEARNING.md",
            "shared/LEARNING_PATH_SCHEMA.md",
        ]
        for relative in paths:
            with self.subTest(path=relative):
                first_line = (ROOT / relative).read_text(encoding="utf-8").splitlines()[0]
                self.assertIn("V0.6.4", first_line)

    def test_v064_protocol_keeps_mechanical_and_human_evidence_separate(self) -> None:
        protocol = (ROOT / "TEST_PROTOCOL_V0.6.4.md").read_text(encoding="utf-8")
        for number in range(36, 51):
            self.assertIn(f"## P{number} —", protocol)
        self.assertIn("机械", protocol)
        self.assertIn("人工", protocol)
        self.assertIn("禁止用字符串 assertion", protocol)
        self.assertIn("Git Learning Sync", protocol)

    def test_evolution_document_marks_history_evidence_boundary(self) -> None:
        evolution = (ROOT / "docs" / "PROJECT_EVOLUTION.md").read_text(
            encoding="utf-8"
        )
        for version in range(1, 7):
            self.assertIn(f"## V0.{version}", evolution)
        self.assertIn("## V0.6.1", evolution)
        self.assertIn("## V0.6.2", evolution)
        self.assertIn("## V0.6.3", evolution)
        self.assertIn("Git-verifiable history begins at commit `c26d70a`", evolution)
        self.assertIn("`02cf6e9`", evolution)
        self.assertIn("Human-directed", evolution)


if __name__ == "__main__":
    unittest.main()
