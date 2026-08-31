import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "tests" / "fixtures" / "v06441"


def load_learning_data():
    path = ROOT / "shared" / "scripts" / "learning_data.py"
    spec = importlib.util.spec_from_file_location("learning_data_v06441", path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


class LessonCohesionAcceptanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.plan = json.loads(
            (FIXTURE / "bplus-tree-gold" / "lesson-plan.json").read_text(encoding="utf-8")
        )

    def test_pace_a_cognitive_steps_do_not_force_separate_lessons(self) -> None:
        first = self.plan["core_route"][0]
        self.assertGreaterEqual(len(first["required_cognitive_units"]), 3)
        self.assertEqual(first["closure"], "required")
        self.assertIn("page-fanout", first["concept_ids"])
        self.assertIn("leaf-range-scan", first["concept_ids"])

    def test_pace_b_capability_closure_has_all_required_inputs(self) -> None:
        for lesson in self.plan["core_route"]:
            self.assertTrue(lesson["main_question"])
            self.assertTrue(lesson["target_capability"])
            self.assertTrue(lesson["required_cognitive_units"])
            self.assertEqual(lesson["closure"], "required")

    def test_pace_c_necessary_consequence_is_merged(self) -> None:
        matching = [
            lesson for lesson in self.plan["core_route"]
            if "page-fanout" in lesson["concept_ids"] or "leaf-range-scan" in lesson["concept_ids"]
        ]
        self.assertEqual(len(matching), 1)
        self.assertEqual(matching[0]["id"], "why-bplus-tree-for-databases")

    def test_pace_d_independent_capabilities_stay_separate(self) -> None:
        lesson_for = {}
        for lesson in self.plan["core_route"]:
            for concept_id in lesson["concept_ids"]:
                lesson_for[concept_id] = lesson["id"]
        self.assertNotEqual(lesson_for["page-fanout"], lesson_for["secondary-index"])
        self.assertNotEqual(lesson_for["secondary-index"], lesson_for["leftmost-prefix"])

    def test_pace_e_optional_does_not_block_core(self) -> None:
        optional_ids = {item["id"] for item in self.plan["optional_deepening"]}
        next_after_first = self.plan["next_action_after_core_1"]
        self.assertNotIn(next_after_first["lesson_id"], optional_ids)
        completed = self.plan["next_action_after_core_complete"]
        self.assertIsNone(completed["concept_id"])
        self.assertIn("核心路线已完成", completed["request"])
        self.assertNotIn("page-split", json.dumps(completed))

    def test_pace_f_core_is_goal_relative(self) -> None:
        reclassification = self.plan["goal_relative_reclassification"]
        self.assertIn("write-performance", reclassification["target"])
        self.assertEqual(reclassification["promote_to_core"], ["write-path-tradeoffs"])

    def test_pace_g_no_knowledge_dump_contract_is_preserved(self) -> None:
        principles = (ROOT / "shared" / "PRINCIPLES.md").read_text(encoding="utf-8")
        guided = (ROOT / "shared" / "GUIDED_LEARNING.md").read_text(encoding="utf-8")
        self.assertIn("One Cognitive Change Controls Step Size, Not Lesson Size", principles)
        self.assertIn("Same Topic Is Not Same Lesson", principles)
        self.assertIn("Progressive 不等于 Interactive micro-course", guided)

    def test_pace_h_existing_dialogue_contracts_remain(self) -> None:
        principles = (ROOT / "shared" / "PRINCIPLES.md").read_text(encoding="utf-8")
        for phrase in (
            "Conversation Is a First-Class Teaching Surface",
            "No Off-Screen Core Teaching",
            "Resource-Orchestrated, Not Resource-Replaced",
            "Note Core CU ⊆ Dialogue Delivered CU",
        ):
            self.assertIn(phrase, principles)

    def test_skill_contracts_include_closure_and_core_routing(self) -> None:
        explain = (ROOT / ".agents" / "skills" / "learn-explain" / "SKILL.md").read_text(encoding="utf-8")
        start = (ROOT / ".agents" / "skills" / "learn-start" / "SKILL.md").read_text(encoding="utf-8")
        hub = (ROOT / ".agents" / "skills" / "learn-hub" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("Capability Closure Gate", explain)
        self.assertIn("Lesson Cohesion Pass", start)
        self.assertIn("不自动进入 Optional", hub)

    def test_human_pace_gate_exists_and_is_not_faked(self) -> None:
        gate = (FIXTURE / "P116-HUMAN-PACE-GATE.md").read_text(encoding="utf-8")
        for field in (
            "Core lessons required:",
            "Required “继续” count:",
            "Did every required lesson create a distinct capability?:",
            "Did any optional topic block core completion?:",
            "Human pace verdict: PASS / PARTIAL / FAIL",
        ):
            self.assertIn(field, gate)
        self.assertIn("NOT RUN", gate)

    def test_0644_migration_is_lazy_and_keeps_old_markdown_bytes(self) -> None:
        ld = load_learning_data()
        with tempfile.TemporaryDirectory() as raw:
            learn_root = Path(raw) / ".learn"
            topic_root = learn_root / "topics" / "bplus-tree"
            topic_root.mkdir(parents=True)
            path = topic_root / "LEARNING_PATH.md"
            old_body = "# Old five lessons\n\n1. fanout\n2. leaf scan\n3. lookup\n4. prefix\n5. split\n"
            path.write_text(old_body, encoding="utf-8")
            before = hashlib.sha256(path.read_bytes()).hexdigest()
            state_path = topic_root / "state.json"
            state = {
                "schema_version": "0.6.4.4-alpha",
                "topic": "B+ Tree",
                "slug": "bplus-tree",
                "category": "database",
                "created_at": "2026-08-30T10:00:00+08:00",
                "updated_at": "2026-08-30T10:00:00+08:00",
                "overview_path": None,
                "learning_path_path": "topics/bplus-tree/LEARNING_PATH.md",
                "teaching_strategy": None,
                "concepts": [],
                "next_action": {"skill": "learn-explain", "concept_id": None, "request": "old route"},
            }
            migrated, changed = ld.migrate_state(state, state_path, ld.real_now())
            self.assertTrue(changed)
            self.assertEqual(migrated["schema_version"], "0.6.4.4.1-alpha")
            self.assertEqual(migrated["next_action"], state["next_action"])
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), before)
            self.assertEqual(path.read_text(encoding="utf-8"), old_body)


if __name__ == "__main__":
    unittest.main()
