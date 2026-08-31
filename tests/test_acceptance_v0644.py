from __future__ import annotations

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT_DIR = ROOT / "shared" / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))

import learning_data as ld  # noqa: E402
import source_data as sd  # noqa: E402


FIXTURE_ROOT = ROOT / "tests" / "fixtures" / "v0644"
TRACE = FIXTURE_ROOT / "dialogue-note-trace.json"
SURFACES = FIXTURE_ROOT / "teaching-surface-cases.json"
HUMAN_GATES = FIXTURE_ROOT / "P111-P115-HUMAN-GATES.md"
EXPLAIN = ROOT / ".agents" / "skills" / "learn-explain" / "SKILL.md"
START = ROOT / ".agents" / "skills" / "learn-start" / "SKILL.md"
REVIEW = ROOT / ".agents" / "skills" / "learn-review" / "SKILL.md"
HUB = ROOT / ".agents" / "skills" / "learn-hub" / "SKILL.md"
GUIDED = ROOT / "shared" / "GUIDED_LEARNING.md"
NOTE_SCHEMA = ROOT / "shared" / "NOTE_SCHEMA.md"
MIGRATION = ROOT / "shared" / "MIGRATION.md"
PROTOCOL = ROOT / "TEST_PROTOCOL_V0.6.4.4.md"
OLD_HUMAN_GATE = ROOT / "tests" / "fixtures" / "v0643" / "P97-HUMAN-RELEARN.md"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


class V0644AcceptanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.trace = json.loads(read(TRACE))
        cls.surfaces = json.loads(read(SURFACES))

    def test_p98_conversation_sufficiency_precedes_persistence(self) -> None:
        sufficiency = self.trace["conversation_sufficiency"]
        self.assertEqual(
            set(sufficiency),
            {
                "main_problem",
                "learning_bridge",
                "human_model",
                "teaching_artifact",
                "explanation",
                "result",
                "minimum_usable_mental_model",
                "natural_stop",
            },
        )
        self.assertTrue(all(str(value).strip() for value in sufficiency.values()))
        explain = read(EXPLAIN)
        self.assertLess(
            explain.index("Conversation Sufficiency Gate"),
            explain.index("## 阶段收尾：先教学，后一次持久化"),
        )

    def test_p99_no_off_screen_core_uses_explicit_cu_subset(self) -> None:
        delivered = set(self.trace["delivered_cognitive_units"])
        persisted = set(self.trace["persisted_cognitive_units"])
        self.assertTrue(persisted <= delivered)
        self.assertIn("planned_note_core_units ⊆ delivered_cognitive_units", read(EXPLAIN))

    def test_p100_dialogue_can_be_richer_without_text_identity(self) -> None:
        delivered = set(self.trace["delivered_cognitive_units"])
        persisted = set(self.trace["persisted_cognitive_units"])
        self.assertGreater(len(delivered), len(persisted))
        self.assertTrue(any(unit.startswith("DIALOGUE-") for unit in delivered - persisted))
        self.assertIn("不要求文字一致", read(EXPLAIN))

    def test_p101_persistence_cannot_expand_core(self) -> None:
        persisted = set(self.trace["persisted_cognitive_units"])
        discovered = set(self.trace["source_discovered_but_not_taught"])
        deferred = set(self.trace["deferred_cognitive_units"])
        self.assertTrue(discovered.isdisjoint(persisted))
        self.assertTrue(discovered <= deferred)
        self.assertIn("不能 `Discover / Expand Core Scope / Add New Major Concept", read(EXPLAIN))

    def test_p102_note_failure_does_not_erase_teaching(self) -> None:
        failure = self.trace["persistence_failure"]
        self.assertTrue(failure["dialogue_core_delivered"])
        self.assertEqual(failure["note_write_status"], "blocked")
        self.assertFalse(failure["note_path_updated"])
        self.assertFalse(failure["persistence_success_recorded"])
        self.assertFalse(failure["reteaching_required"])
        self.assertIn("Note write、merge 或 verify 失败", read(EXPLAIN))

    def test_p103_simple_java_api_selects_ai_native(self) -> None:
        case = self.surfaces["simple_java_api"]
        self.assertEqual(case["selected_surface"], "ai_native")
        self.assertEqual(case["artifact"], "micro_example")
        self.assertEqual(case["searches"], 0)
        self.assertIn("简单或导航成本高的 Scope 默认 AI-native", read(START))

    def test_p104_official_doc_guidance_is_narrow_and_tutored(self) -> None:
        case = self.surfaces["official_guided"]
        for field in ("why", "before", "scope", "focus", "ignore", "carry_questions", "after"):
            self.assertTrue(case[field])
        self.assertEqual(len(case["primary_resources"]), 1)

    def test_p105_article_guidance_has_before_during_after_contract(self) -> None:
        case = self.surfaces["article_guided"]
        for field in ("why", "scope", "focus", "ignore", "carry_questions", "after"):
            self.assertTrue(case[field])
        self.assertEqual(case["selected_surface"], "article_guided")

    def test_p106_guided_resource_is_not_a_link_dump(self) -> None:
        for name in ("official_guided", "article_guided", "video_guided_tls"):
            case = self.surfaces[name]
            count = len(case.get("primary_resources", [])) + len(
                case.get("supplementary_resources", [])
            )
            self.assertLessEqual(count, 2, name)
        guided = read(GUIDED)
        self.assertIn("1 个 primary", guided)
        self.assertIn("不能只给链接", guided)

    def test_p107_video_guidance_never_fabricates_timestamps(self) -> None:
        case = self.surfaces["video_guided_tls"]
        self.assertTrue(case["purpose"])
        self.assertTrue(case["scope"])
        self.assertTrue(case["focus"])
        self.assertTrue(case["ignore"])
        self.assertTrue(case["after"])
        self.assertIsNone(case["recommended_segment"])
        with tempfile.TemporaryDirectory() as raw:
            learn_root = Path(raw) / ".learn"
            learn_root.mkdir()
            source = {
                "source_id": "S001",
                "title": "TLS animation",
                "type": "video",
                "url": "https://example.com/tls",
                "authority": "authoritative",
                "added_at": "2026-08-31T10:00:00+08:00",
                "last_checked_at": "2026-08-31T10:00:00+08:00",
                "content_hash": None,
                "revision": None,
                "status": "current",
                "sync_policy": "metadata_only",
                "version": None,
                "language": "en",
                "tags": ["tls"],
                "roles": ["teaching"],
                "creator": "Example creator",
                "selected_scope": case["scope"],
                "recommended_segment": None,
                "reason": case["purpose"],
            }
            errors, _ = sd.validate_source_record(learn_root, source, "video")
        self.assertEqual(errors, [])

    def test_p108_user_can_decline_external_resource(self) -> None:
        case = self.surfaces["user_declines"]
        self.assertEqual(case["selected_surface"], "ai_native")
        self.assertFalse(case["blocked"])
        self.assertIn("立即切回 AI-native", read(EXPLAIN))

    def test_p109_resource_does_not_replace_note_core(self) -> None:
        tls = self.surfaces["video_guided_tls"]
        self.assertEqual(
            tls["core_note_units"],
            ["certificate-authentication", "key-agreement", "symmetric-transport"],
        )
        self.assertIn("Core 不依赖链接", read(NOTE_SCHEMA))

    def test_p110_teaching_resource_does_not_replace_evidence(self) -> None:
        roles = self.surfaces["source_roles"]
        self.assertEqual(roles["teaching_resource"]["roles"], ["teaching"])
        self.assertEqual(roles["evidence_source"]["roles"], ["evidence"])
        self.assertFalse(roles["teaching_resource_is_evidence_replacement"])

    def test_p111_cross_model_human_gate_has_two_unrun_profiles(self) -> None:
        record = read(HUMAN_GATES)
        self.assertIn("Profile A — strong reasoning model", record)
        self.assertIn("Profile B — balanced model", record)
        self.assertGreaterEqual(record.count("Dialogue felt complete without Note?:"), 2)
        self.assertIn("Status: **NOT RUN**", record)
        self.assertNotIn("Status: **PASS**", record)

    def test_p112_dialogue_note_parity_remains_a_human_semantic_gate(self) -> None:
        record = read(HUMAN_GATES)
        self.assertIn("Note 中有没有第一次出现的新核心知识?:", record)
        self.assertIn("不能判断语义包含", record)
        self.assertIn("不是字符串匹配", read(NOTE_SCHEMA))

    def test_p113_resource_roi_keeps_simple_and_integration_gold_cases(self) -> None:
        self.assertEqual(self.surfaces["simple_java_api"]["selected_surface"], "ai_native")
        integration = self.surfaces["integration"]
        self.assertEqual(integration["artifact"], "complete_prototype")
        self.assertEqual(integration["selected_surface"], "mixed")
        self.assertIn("Resource Teaching Gain", read(GUIDED))

    def test_p114_chat_agnostic_resume_and_lazy_migration(self) -> None:
        record = read(HUMAN_GATES)
        self.assertIn("Original chat available?: NO", record)
        self.assertIn("Conversation ID used?: NO", record)
        for contract in (read(HUB), read(MIGRATION)):
            self.assertIn("transcript", contract)

        original = json.loads(
            read(ROOT / "tests" / "fixtures" / "v0643" / "tcp-handshake-gold" / "state.json")
        )
        original["schema_version"] = "0.6.4.3-alpha"
        original["unknown_v0643_field"] = {"preserve": True}
        migrated, changed = ld.migrate_state(
            copy.deepcopy(original),
            Path(".learn/topics/computer-networking/state.json"),
            ld.real_now(),
        )
        self.assertTrue(changed)
        self.assertEqual(migrated["schema_version"], ld.SCHEMA_VERSION)
        self.assertEqual(migrated["unknown_v0643_field"], {"preserve": True})
        self.assertNotIn("dialogue_delivered", migrated)
        self.assertNotIn("last_teaching_surface", migrated)

    def test_p115_note_relearn_p97_is_preserved_and_not_run(self) -> None:
        old = read(OLD_HUMAN_GATE)
        current = read(HUMAN_GATES)
        for field in (
            "Original chat available?: NO",
            "Time to understand:",
            "Needed another file?:",
            "Could explain core idea after reading?:",
            "Would voluntarily continue reading?:",
            "Human verdict:",
        ):
            self.assertIn(field, old)
            self.assertIn(field, current)
        self.assertIn("Status: **NOT RUN**", current)

    def test_review_issue_kinds_are_schema_valid_but_not_learner_errors(self) -> None:
        self.assertTrue(
            {"dialogue_teaching_gap", "note_relearning_gap", "resource_selection_gap"}
            <= ld.TUTORIAL_ISSUE_KINDS
        )
        review = read(REVIEW)
        self.assertIn("user_knowledge_gap", review)
        self.assertIn("不把 Concept 加入 `weak_areas`", review)

    def test_protocol_contains_p98_through_p115_and_honest_human_status(self) -> None:
        protocol = read(PROTOCOL)
        for number in range(98, 116):
            self.assertIn(f"## P{number} —", protocol)
        for gate in (
            "Dialogue First-Learn: NOT RUN",
            "Note Relearn: NOT RUN",
            "Cross Model: NOT RUN",
            "Resource Guided: NOT RUN",
        ):
            self.assertIn(gate, protocol)
        self.assertIn("不能用字符串匹配冒充语义包含", protocol)


if __name__ == "__main__":
    unittest.main()
