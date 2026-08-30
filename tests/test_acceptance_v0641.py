from __future__ import annotations

import argparse
import io
import re
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT_DIR = ROOT / "shared" / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))

import learning_data as ld  # noqa: E402
import source_data as sd  # noqa: E402


FIXTURE_ROOT = ROOT / "tests" / "fixtures" / "v0641" / "comparable-comparator"
NOTE_PATH = FIXTURE_ROOT / "notes" / "comparable-comparator.md"
PROTOTYPE_PATH = FIXTURE_ROOT / "prototype" / "SortingDemo.java"
PROTOCOL_PATH = ROOT / "TEST_PROTOCOL_V0.6.4.1.md"
FIXTURE_TIME = "2026-08-20T10:00:00+08:00"


def fixture_note() -> str:
    return NOTE_PATH.read_text(encoding="utf-8")


def fenced_blocks(text: str, language: str) -> list[str]:
    pattern = re.compile(rf"```{re.escape(language)}\s*\n(.*?)```", re.DOTALL)
    return [match.group(1).rstrip("\n") for match in pattern.finditer(text)]


class V0641AcceptanceTests(unittest.TestCase):
    def test_p51_first_screen_explains_scope_without_a_code_wall(self) -> None:
        note = fixture_note()
        first_screen = note[: note.index("# Part B — 详细学习")]
        for marker in (
            "### 这节要解决什么？",
            "这节只学三件事",
            "学完后",
            "先不用学",
        ):
            self.assertIn(marker, first_screen)
        self.assertNotIn("```java", first_screen)
        self.assertNotIn("# Part A — 快速复习", first_screen)
        self.assertLess(len(first_screen.splitlines()), 40)

    def test_p52_progressive_code_keeps_full_implementation_in_prototype(self) -> None:
        note = fixture_note()
        java_blocks = fenced_blocks(note, "java")
        self.assertGreaterEqual(len(java_blocks), 4)
        self.assertTrue(all(len(block.splitlines()) <= 12 for block in java_blocks))
        self.assertIn("../prototype/SortingDemo.java", note)
        self.assertGreater(len(PROTOTYPE_PATH.read_text(encoding="utf-8").splitlines()), 30)

    def test_p53_one_new_idea_per_step_has_progressive_order(self) -> None:
        note = fixture_note()
        positions = [
            note.index("### Step 1 — 先建立默认顺序：Comparable"),
            note.index("### Step 2 — 再增加临时顺序：Comparator"),
            note.index("Comparator.comparing(product -> product.name)"),
            note.index("### Common 1 — 只增加倒序：reversed"),
            note.index("### Common 2 — 再增加同价规则：thenComparing"),
        ]
        self.assertEqual(positions, sorted(positions))

    def test_p54_reading_layers_make_core_a_sufficient_stop_point(self) -> None:
        note = fixture_note()
        core = note.index("## Level 1 — Core")
        stop = note.index("## Core Stop Point")
        common = note.index("## Level 2 — Common Usage")
        advanced = note.index("## Level 3 — Advanced / Edge Cases")
        self.assertLess(core, stop)
        self.assertLess(stop, common)
        self.assertLess(common, advanced)
        self.assertIn("可以继续下一 Concept", note[stop:common])

    def test_p55_protocol_keeps_motivation_as_a_human_gate(self) -> None:
        protocol = PROTOCOL_PATH.read_text(encoding="utf-8")
        self.assertIn("## P55 — Tutorial Motivation / Readability（人工，主门禁）", protocol)
        self.assertIn("存在 `Level 1` 标题不能自动判通过", protocol)
        self.assertIn("不能代替 Human Validation", protocol)

    def test_p56_full_code_is_linked_and_not_duplicated_in_note(self) -> None:
        note = fixture_note()
        prototype = PROTOTYPE_PATH.read_text(encoding="utf-8")
        self.assertIn("完整 runnable implementation 不在这里复制", note)
        self.assertNotIn("public static void main", note)
        self.assertIn("public static void main", prototype)
        self.assertNotIn(prototype.strip(), note)

    def test_p57_quick_review_is_findable_but_not_the_relearning_entry(self) -> None:
        note = fixture_note()
        entry = note.index("## Tutorial Entry / 从这里开始")
        core = note.index("## Level 1 — Core")
        quick = note.index("# Part A — 快速复习")
        self.assertLess(entry, core)
        self.assertLess(core, quick)
        self.assertIn("重新学习者从 Core 开始", (ROOT / "shared" / "NOTE_SCHEMA.md").read_text(encoding="utf-8"))

    def test_p58_personal_evidence_contract_rejects_session_summary(self) -> None:
        note = fixture_note()
        self.assertNotIn("# Part C — 我的学习证据", note)
        for forbidden in ("用户要求学习", "本次介绍了", "今天学习了"):
            self.assertNotIn(forbidden, note)
        contract = (ROOT / "shared" / "NOTE_SCHEMA.md").read_text(encoding="utf-8")
        self.assertIn("普通 Session Summary", contract)
        self.assertIn("真实 Practice / Review 错误", contract)

    def test_p59_v064_migration_preserves_old_note_bytes(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            learn_root = Path(raw) / ".learn"
            topic_root = learn_root / "topics" / "java"
            old_note = topic_root / "notes" / "sorting.md"
            old_note.parent.mkdir(parents=True)
            old_bytes = b"# Old Tutorial\r\n\r\nUser section and a long code block stay byte-identical.\r\n"
            old_note.write_bytes(old_bytes)
            state_path = topic_root / "state.json"
            ld.write_json_atomic(
                state_path,
                {
                    "schema_version": "0.6.4-alpha",
                    "topic": "Java",
                    "slug": "java",
                    "category": "programming",
                    "created_at": FIXTURE_TIME,
                    "updated_at": FIXTURE_TIME,
                    "current_mode": "select",
                    "teaching_strategy": None,
                    "survey": {},
                    "overview_path": None,
                    "learning_path_path": None,
                    "concepts": [
                        {
                            "id": "sorting",
                            "note_path": "topics/java/notes/sorting.md",
                            "important_errors": [],
                            "value_signals": {},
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
                    "next_action": None,
                },
            )
            args = argparse.Namespace(
                learn_root=str(learn_root), start=None, max_parent_levels=8
            )
            with redirect_stdout(io.StringIO()):
                self.assertEqual(ld.command_migrate(args), 0)
            self.assertEqual(old_note.read_bytes(), old_bytes)
            migrated = ld.load_json(state_path)
            self.assertEqual(migrated["schema_version"], ld.SCHEMA_VERSION)
            self.assertNotIn("tutorial_quality", migrated["concepts"][0])

    def test_p60_progressive_explain_does_not_wait_after_each_step(self) -> None:
        explain = (
            ROOT / ".agents" / "skills" / "learn-explain" / "SKILL.md"
        ).read_text(encoding="utf-8")
        self.assertIn("Step 1 → Step 2 → Step 3", explain)
        self.assertIn("**不得**在每个 Step 停下来等用户回答", explain)
        self.assertIn("用户主动说不懂时", explain)

    def test_p61_comparable_comparator_regression_fixture(self) -> None:
        note = fixture_note()
        first_screen = note[: note.index("# Part B — 详细学习")]
        core = note[note.index("## Level 1 — Core") : note.index("## Core Stop Point")]
        common = note[note.index("## Level 2 — Common Usage") :]
        advanced = note[note.index("## Level 3 — Advanced / Edge Cases") :]

        self.assertIn("Comparable` = 一个类型自己定义的默认排序", first_screen)
        self.assertIn("Comparator` = 某一次从外部传入的临时排序", first_screen)
        self.assertNotIn("```", first_screen)
        self.assertLess(core.index("Comparable"), core.index("Comparator"))
        self.assertIn("Comparator.comparing", core)
        self.assertIn("对应结果紧跟在这里", core)
        self.assertIn(".reversed()", common)
        self.assertIn(".thenComparing", common)
        self.assertIn("匿名 `Comparator`", advanced)
        for edge in ("TreeSet / TreeMap", "equals", "nullsFirst", "溢出", "contract"):
            self.assertIn(edge, advanced)

        protocol = PROTOCOL_PATH.read_text(encoding="utf-8")
        for number in range(51, 62):
            self.assertIn(f"## P{number} —", protocol)
        self.assertIn("真实学习者结果必须单独记录", protocol)

        with tempfile.TemporaryDirectory() as raw:
            learn_root = Path(raw) / ".learn"
            topic_root = learn_root / "topics" / "java"
            topic_root.mkdir(parents=True)
            ld.write_json_atomic(
                topic_root / "state.json",
                {
                    "schema_version": ld.SCHEMA_VERSION,
                    "topic": "Java",
                    "slug": "java",
                    "created_at": FIXTURE_TIME,
                    "updated_at": FIXTURE_TIME,
                },
            )
            source_specs = (
                ("Comparable", "https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/Comparable.html"),
                ("Comparator", "https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/Comparator.html"),
                ("List.sort", "https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/List.html#sort(java.util.Comparator)"),
                ("Integer.compare", "https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/Integer.html#compare(int,int)"),
            )
            for title, url in source_specs:
                sd.register_source(
                    learn_root,
                    "java",
                    title=title,
                    source_type="official_api",
                    authority="official_api",
                    url=url,
                    checked=True,
                )
            target_note = topic_root / "notes" / "comparable-comparator.md"
            target_note.parent.mkdir(parents=True)
            target_note.write_text(note, encoding="utf-8")
            verification = sd.verify_note_sources(
                learn_root,
                "java",
                "topics/java/notes/comparable-comparator.md",
            )
            self.assertTrue(verification["valid"])
            self.assertEqual(
                verification["verified_source_ids"],
                ["S001", "S002", "S003", "S004"],
            )


if __name__ == "__main__":
    unittest.main()
