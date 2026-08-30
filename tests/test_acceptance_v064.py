from __future__ import annotations

import copy
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT_DIR = ROOT / "shared" / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))

import learning_data as ld  # noqa: E402
import runtime_verify as rv  # noqa: E402
import source_data as sd  # noqa: E402


FIXTURE_TIME = "2026-08-20T10:00:00+08:00"


def make_guided_package(root: Path) -> Path:
    learn_root = root / ".learn"
    topic_root = learn_root / "topics" / "python"
    topic_root.mkdir(parents=True)
    overview = topic_root / "OVERVIEW.md"
    overview.write_text("# Python\n\n## Map\n\n- Types\n", encoding="utf-8")
    learning_path = topic_root / "LEARNING_PATH.md"
    learning_path.write_text(
        """# Python Learning Path

## Stage 1 — Foundation

### 1. Types

Tutorial 尚未生成；回复“继续”进入本课。

同时查看：
prototype/main.py:1-3

你应该理解：
- 值怎样进入程序

暂时不用深入：
- metaclass
""",
        encoding="utf-8",
    )
    state = {
        "schema_version": ld.SCHEMA_VERSION,
        "topic": "Python",
        "slug": "python",
        "category": "programming",
        "created_at": FIXTURE_TIME,
        "updated_at": FIXTURE_TIME,
        "current_mode": "select",
        "teaching_strategy": {
            "mode": "novice",
            "scope": {"kind": "survey", "concept_id": None},
            "prerequisite_distance": "large",
            "basis": ["first contact"],
            "transfer_from": [],
            "assessed_at": FIXTURE_TIME,
        },
        "survey": {
            "source_verification": {
                "status": "not_applicable",
                "checked_at": None,
                "source_ids": [],
                "freshness": "not_applicable",
            },
            "prerequisite_assessment_status": "done",
            "primer_status": "done",
            "conceptual_preload_status": "done",
            "prototype_status": "not_applicable",
            "runtime_verification": {
                "status": "not_applicable",
                "checked_at": None,
            },
            "guided_walkthrough_status": "done",
            "knowledge_map_status": "ready",
            "completed_at": FIXTURE_TIME,
        },
        "overview_path": "topics/python/OVERVIEW.md",
        "learning_path_path": "topics/python/LEARNING_PATH.md",
        "concepts": [
            {
                "id": "types",
                "name": "Types",
                "area": "foundation",
                "exposure": "seen",
                "priority": "high",
                "learning_status": "seen",
                "selected_depth": "none",
                "value_signals": {"dependency": "high"},
                "important_errors": [],
                "note_path": None,
                "source_grounding": {
                    "status": "unverified",
                    "source_ids": [],
                    "last_verified_at": None,
                },
                "review_schedule": None,
            }
        ],
        "deferred_topics": [],
        "completed_deep_dives": [],
        "weak_areas": [],
        "practice_records": [],
        "review_records": [],
        "pending_review": None,
        "next_action": {
            "skill": "learn-explain",
            "concept_id": "types",
            "request": "按默认路线学习 Types",
            "reason": "它是后续语法的前置",
        },
    }
    state_path = topic_root / "state.json"
    ld.write_json_atomic(state_path, state)
    ld.write_json_atomic(topic_root / "sources" / "registry.json", sd.empty_registry("python"))
    index = ld.build_index(None, [(state_path, state)], ld.real_now(), activate="python")
    index, _ = ld.finalize_index_timestamp(None, index, ld.real_now())
    ld.write_json_atomic(learn_root / "index.json", index)
    return learn_root


class V064AcceptanceTests(unittest.TestCase):
    def test_p36_teaching_modes_are_scope_local_and_structurally_valid(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            learn_root = make_guided_package(Path(raw))
            state_path = learn_root / "topics" / "python" / "state.json"
            base = ld.load_json(state_path)
            cases = (
                ("novice", "large", []),
                ("transfer", "medium", ["Java"]),
                ("fast", "small", []),
            )
            for mode, distance, transfer_from in cases:
                with self.subTest(mode=mode):
                    state = copy.deepcopy(base)
                    state["teaching_strategy"].update(
                        {
                            "mode": mode,
                            "prerequisite_distance": distance,
                            "transfer_from": transfer_from,
                        }
                    )
                    errors, _ = ld.validate_state(learn_root, state_path, state)
                    self.assertEqual(errors, [])
            contract = (ROOT / "shared" / "GUIDED_LEARNING.md").read_text(
                encoding="utf-8"
            )
            self.assertIn("不要求用户反复选模式", contract)
            self.assertIn("同一 Topic 的不同 Concept 可以使用不同 mode", contract)

    def test_p37_p38_p39_and_p48_start_contract_preserves_guided_speed(self) -> None:
        start = (ROOT / ".agents" / "skills" / "learn-start" / "SKILL.md").read_text(
            encoding="utf-8"
        )
        self.assertLess(start.index("Prerequisite Assessment"), start.index("Artifact Selection"))
        self.assertLess(start.index("Artifact Selection"), start.index("Prerequisite Primer"))
        self.assertLess(start.index("Prerequisite Primer"), start.index("Conceptual Preload"))
        self.assertLess(start.index("Conceptual Preload"), start.index("Minimal Learning Surface"))
        self.assertLess(
            start.index("### 8. Runtime Verification"),
            start.index("### 10. Artifact-adapted Walkthrough"),
        )
        for required in (
            "Read / 看哪里",
            "Understand",
            "Ignore for now",
            "不等待、不评分、不改 confidence、不切 Review",
            "5～10 个核心站点",
            "不自动 Explain 第一课",
        ):
            self.assertIn(required, start)

    def test_p40_p41_tutorial_quality_metadata_does_not_replace_human_gate(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            learn_root = make_guided_package(Path(raw))
            state_path = learn_root / "topics" / "python" / "state.json"
            state = ld.load_json(state_path)
            state["concepts"][0]["tutorial_quality"] = {
                "status": "complete",
                "scope": "Types basics",
                "checked_at": FIXTURE_TIME,
                "missing": [],
            }
            self.assertEqual(ld.validate_state(learn_root, state_path, state)[0], [])
            note_contract = (ROOT / "shared" / "NOTE_SCHEMA.md").read_text(
                encoding="utf-8"
            )
            explain = (
                ROOT / ".agents" / "skills" / "learn-explain" / "SKILL.md"
            ).read_text(encoding="utf-8")
            self.assertIn("如何阅读", note_contract)
            self.assertIn("不复制", note_contract)
            self.assertIn("明显不满足时", explain)
            self.assertIn("不能写“完整 Tutorial”", explain)

    def test_p42_p43_and_p50_learning_path_resolves_continue_from_clean_state(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            learn_root = make_guided_package(Path(raw))
            errors, _ = ld.validate_all(learn_root)
            self.assertEqual(errors, [])
            route = ld.continue_route(learn_root)
            self.assertEqual(route["topic_id"], "python")
            self.assertEqual(route["learning_path_path"], "topics/python/LEARNING_PATH.md")
            self.assertEqual(route["next_action"]["skill"], "learn-explain")
            self.assertEqual(route["next_action"]["concept_id"], "types")

    def test_p45_and_p47_source_roles_and_checked_status_regression(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            learn_root = make_guided_package(Path(raw))
            both = sd.register_source(
                learn_root,
                "python",
                title="Official tutorial",
                source_type="official_docs",
                authority="official_docs",
                url="https://example.com/tutorial",
                checked=True,
                roles=["evidence", "teaching"],
            )
            unknown = sd.register_source(
                learn_root,
                "python",
                title="Unchecked article",
                source_type="technical_blog",
                authority="high_quality_blog",
                url="https://example.com/article",
            )
            changed = sd.register_source(
                learn_root,
                "python",
                title="Changed guide",
                source_type="release_notes",
                authority="official_release",
                url="https://example.com/release",
                checked=True,
                status="changed",
            )
            repeated = sd.register_source(
                learn_root,
                "python",
                title="Official tutorial renamed",
                source_type="official_docs",
                authority="official_docs",
                url="https://example.com/tutorial#section",
                checked=True,
            )
            self.assertEqual(both["source"]["status"], "current")  # type: ignore[index]
            self.assertEqual(both["source"]["roles"], ["evidence", "teaching"])  # type: ignore[index]
            self.assertEqual(unknown["source"]["status"], "unknown")  # type: ignore[index]
            self.assertEqual(changed["source"]["status"], "changed")  # type: ignore[index]
            self.assertEqual(
                both["source"]["source_id"], repeated["source"]["source_id"]  # type: ignore[index]
            )

    def test_p46_runtime_verification_catches_wrong_symbol_and_bad_file(self) -> None:
        passed = rv.verify_python_import("json", symbol="dumps")
        wrong_symbol = rv.verify_python_import("json", symbol="DefinitelyMissing")
        self.assertEqual(passed["status"], "passed")
        self.assertEqual(wrong_symbol["status"], "failed")

        with tempfile.TemporaryDirectory() as raw:
            learn_root = Path(raw) / ".learn"
            prototype = learn_root / "topics" / "python" / "prototype"
            prototype.mkdir(parents=True)
            good = prototype / "good.py"
            bad = prototype / "bad.py"
            good.write_text("print('runtime-ok')\n", encoding="utf-8")
            bad.write_text("from json import DefinitelyMissing\n", encoding="utf-8")
            compiled = rv.verify_python_file(
                learn_root,
                "topics/python/prototype/good.py",
                mode="compile",
                timeout_seconds=5,
            )
            ran = rv.verify_python_file(
                learn_root,
                "topics/python/prototype/good.py",
                mode="run",
                timeout_seconds=5,
            )
            failed = rv.verify_python_file(
                learn_root,
                "topics/python/prototype/bad.py",
                mode="run",
                timeout_seconds=5,
            )
            self.assertEqual(compiled["status"], "passed")
            self.assertEqual(ran["status"], "passed")
            self.assertIn("runtime-ok", ran["stdout"])
            self.assertEqual(failed["status"], "failed")

    def test_p49_seen_is_explicitly_not_mastery(self) -> None:
        state_schema = (ROOT / "shared" / "STATE_SCHEMA.md").read_text(
            encoding="utf-8"
        )
        overview_schema = (ROOT / "shared" / "OVERVIEW_SCHEMA.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("仅在 Survey / 地图中见过，尚未正式学习", state_schema)
        self.assertIn("仅在 Survey 中见过", overview_schema)
        self.assertIn("不能单独把 Concept 标成 `working` 或 `strong`", state_schema)


if __name__ == "__main__":
    unittest.main()
