from __future__ import annotations

import copy
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT_DIR = ROOT / "shared" / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))

import learning_data as ld  # noqa: E402
import source_data as sd  # noqa: E402


FIXTURE_ROOT = ROOT / "tests" / "fixtures" / "v0643"
TCP_ROOT = FIXTURE_ROOT / "tcp-handshake-gold"
TCP_NOTE = TCP_ROOT / "notes" / "tcp-handshake.md"
COMPARISON_NOTE = (
    FIXTURE_ROOT / "tcp-vs-udp-gold" / "notes" / "tcp-vs-udp.md"
)
PROGRAMMING_NOTE = (
    FIXTURE_ROOT
    / "comparable-comparator-gold"
    / "notes"
    / "comparable-comparator.md"
)
COGNITIVE_UNITS = FIXTURE_ROOT / "cognitive-units.json"
HUMAN_GATE = FIXTURE_ROOT / "P97-HUMAN-RELEARN.md"
PROTOCOL = ROOT / "TEST_PROTOCOL_V0.6.4.3.md"
JAVA_HARNESS = (
    ROOT
    / "tests"
    / "fixtures"
    / "v0642"
    / "comparable-comparator-gold"
    / "runtime"
    / "ComparableComparatorHarness.java"
)
RAG_PROTOTYPE = (
    ROOT
    / "tests"
    / "fixtures"
    / "v0642"
    / "rag-complete-prototype"
    / "prototype"
    / "rag_demo.py"
)
FIXTURE_TIME = "2026-08-20T10:00:00+08:00"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def section(text: str, start: str, end: str) -> str:
    return text[text.index(start) : text.index(end)]


def java_tools_available() -> bool:
    return shutil.which("javac") is not None and shutil.which("java") is not None


class V0643AcceptanceTests(unittest.TestCase):
    def test_p79_problem_precedes_taxonomy_in_comparison_gold(self) -> None:
        note = read(COMPARISON_NOTE)
        first_table = note.index("| 需求 | TCP | UDP |")
        self.assertLess(note.index("2 GB 的压缩包"), note.index("实时语音"))
        self.assertLess(note.index("实时语音"), note.index("## 到这里先停"))
        self.assertLess(note.index("## 到这里先停"), first_table)
        self.assertNotIn("|---|", note[: note.index("## 到这里先停")])

    def test_p80_one_cognitive_change_uses_before_after_semantics(self) -> None:
        budget = json.loads(read(COGNITIVE_UNITS))
        units = budget["core_units"]
        self.assertEqual([unit["id"] for unit in units], ["CU1", "CU2", "CU3"])
        for unit in units:
            self.assertTrue(unit["before"].strip())
            self.assertTrue(unit["after"].strip())
            self.assertNotEqual(unit["before"], unit["after"])
        self.assertIn("学前：", read(TCP_NOTE))
        self.assertIn("学后：", read(TCP_NOTE))

    def test_p81_cognitive_load_budget_defers_independent_models(self) -> None:
        budget = json.loads(read(COGNITIVE_UNITS))
        self.assertGreaterEqual(len(budget["deferred_units"]), 8)
        core = section(read(TCP_NOTE), "## 一次回复为什么还不够", "## 到这里先停")
        for deferred in (
            "ISN",
            "TIME_WAIT",
            "2MSL",
            "CLOSE_WAIT",
            "tcp_tw_reuse",
            "SO_LINGER",
        ):
            self.assertNotIn(deferred, core)
        self.assertIn("one concept, one living note", budget["note_policy"])

    def test_p82_summary_and_quick_review_follow_understanding(self) -> None:
        cases = (
            (read(TCP_NOTE), "## 现在再压缩", "## 复习时看这里"),
            (read(COMPARISON_NOTE), "## 理解以后再看这张表", "## 复习时看这里"),
            (read(PROGRAMMING_NOTE), "## 理解以后再压缩", "## 复习时看这里"),
        )
        for note, summary, quick_review in cases:
            with self.subTest(summary=summary):
                stop = note.index("## 到这里先停")
                self.assertLess(stop, note.index(summary))
                self.assertLess(stop, note.index(quick_review))

    def test_p83_interview_depth_does_not_pollute_tcp_core(self) -> None:
        state = json.loads(read(TCP_ROOT / "state.json"))
        concept = next(item for item in state["concepts"] if item["id"] == "tcp-handshake")
        self.assertEqual(concept["selected_depth"], "interview")
        core = section(read(TCP_NOTE), "## 一次回复为什么还不够", "## 到这里先停")
        for interview_detail in ("TIME_WAIT", "2MSL", "SO_LINGER", "CLOSE_WAIT"):
            self.assertNotIn(interview_detail, core)

    def test_p84_learning_bridge_requires_persisted_transfer_evidence(self) -> None:
        state = json.loads(read(TCP_ROOT / "state.json"))
        strategy = state["teaching_strategy"]
        prior = next(item for item in state["concepts"] if item["id"] == "http-api")
        self.assertEqual(strategy["transfer_from"], ["http-api"])
        self.assertEqual(prior["learning_evidence"]["understanding"], "demonstrated")
        tcp = read(TCP_NOTE)
        self.assertIn("如果你已经写过 HTTP API", tcp)
        self.assertIn("这座桥来自本 Topic 已验证的 HTTP API 学习 evidence", tcp)
        for no_evidence_note in (read(COMPARISON_NOTE), read(PROGRAMMING_NOTE)):
            self.assertNotIn("你已经会", no_evidence_note)
            self.assertNotIn("你已经写过", no_evidence_note)

    def test_p85_learner_surface_is_not_system_navigation(self) -> None:
        for note_path in (TCP_NOTE, COMPARISON_NOTE, PROGRAMMING_NOTE):
            note = read(note_path)
            first_screen = note[:1400]
            with self.subTest(note=note_path.name):
                self.assertRegex(first_screen, r"## .*(问题|选择|商品)")
                for system_term in (
                    "Part A",
                    "Part B",
                    "Part C",
                    "Level 1",
                    "Tutorial Artifact",
                    "Evidence Level",
                    "Core Stop Point",
                ):
                    self.assertNotIn(system_term, first_screen)

    def test_p86_empty_system_sections_are_absent(self) -> None:
        for note_path in (TCP_NOTE, COMPARISON_NOTE, PROGRAMMING_NOTE):
            note = read(note_path)
            with self.subTest(note=note_path.name):
                self.assertNotIn("暂无", note)
                self.assertNotIn("暂未涉及", note)
                self.assertNotIn("Personal Evidence", note)
                self.assertNotRegex(note, r"(?m)^##[^\n]+\n\s*## ")

    def test_p87_narrative_semantics_survive_heading_changes(self) -> None:
        note = read(PROGRAMMING_NOTE)
        renamed = re.sub(r"(?m)^#{1,6} .+$", "## 自然标题", note)
        positions = [
            renamed.index("一个商品对象有名称和价格"),
            renamed.index("implements Comparable"),
            renamed.index("Default price:"),
            renamed.index("修改 `compareTo` 会破坏已经存在的默认价格顺序"),
            renamed.index("Comparator.comparing"),
            renamed.index("你已经可以"),
        ]
        self.assertEqual(positions, sorted(positions))

    def test_p88_delivery_only_is_not_mastery(self) -> None:
        state = json.loads(read(TCP_ROOT / "state.json"))
        concept = next(item for item in state["concepts"] if item["id"] == "tcp-handshake")
        self.assertEqual(
            concept["learning_evidence"],
            {
                "teaching_delivery": "delivered",
                "understanding": "unverified",
                "practice": "none",
                "review": "none",
                "updated_at": FIXTURE_TIME,
            },
        )
        self.assertEqual(concept["confidence"], "unknown")
        self.assertNotEqual(concept["learning_status"], "strong")

    def test_p89_tutorial_quality_is_split_and_human_remains_untested(self) -> None:
        state = json.loads(read(TCP_ROOT / "state.json"))
        concept = next(item for item in state["concepts"] if item["id"] == "tcp-handshake")
        quality = concept["tutorial_quality"]
        self.assertEqual(quality["structural_status"], "passed")
        self.assertEqual(quality["self_sufficiency_status"], "candidate")
        self.assertEqual(
            quality["human_validation"],
            {
                "status": "not_tested",
                "method": None,
                "validated_at": None,
                "evidence_path": None,
            },
        )

    def test_p90_migration_and_validation_cannot_fabricate_human_pass(self) -> None:
        state = json.loads(read(TCP_ROOT / "state.json"))
        legacy = copy.deepcopy(state)
        legacy["schema_version"] = "0.6.4.2-alpha"
        concept = next(item for item in legacy["concepts"] if item["id"] == "tcp-handshake")
        concept.pop("learning_evidence")
        concept.pop("tutorial_issues")
        concept["tutorial_quality"] = {
            "status": "complete",
            "scope": "legacy",
            "checked_at": FIXTURE_TIME,
            "missing": [],
        }
        migrated, changed = ld.migrate_state(
            legacy, Path(".learn/topics/computer-networking/state.json"), ld.real_now()
        )
        migrated_concept = next(
            item for item in migrated["concepts"] if item["id"] == "tcp-handshake"
        )
        self.assertTrue(changed)
        self.assertNotIn("learning_evidence", migrated_concept)
        self.assertEqual(migrated_concept["tutorial_quality"]["status"], "complete")
        self.assertNotIn("human_validation", migrated_concept["tutorial_quality"])

    def test_p91_clean_relearn_fixture_uses_only_portable_learning_files(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            learn_root = Path(raw) / ".learn"
            topic_root = learn_root / "topics" / "computer-networking"
            (topic_root / "notes").mkdir(parents=True)
            (topic_root / "sources").mkdir()
            shutil.copy2(TCP_ROOT / "state.json", topic_root / "state.json")
            shutil.copy2(TCP_ROOT / "LEARNING_PATH.md", topic_root / "LEARNING_PATH.md")
            shutil.copy2(TCP_NOTE, topic_root / "notes" / TCP_NOTE.name)
            shutil.copy2(
                TCP_ROOT / "sources" / "registry.json",
                topic_root / "sources" / "registry.json",
            )

            files = sorted(path.relative_to(learn_root).as_posix() for path in learn_root.rglob("*") if path.is_file())
            self.assertEqual(
                files,
                [
                    "topics/computer-networking/LEARNING_PATH.md",
                    "topics/computer-networking/notes/tcp-handshake.md",
                    "topics/computer-networking/sources/registry.json",
                    "topics/computer-networking/state.json",
                ],
            )
            combined = "\n".join(read(learn_root / path) for path in files)
            self.assertNotRegex(combined.lower(), r"chat[_ -]?id|transcript|original chat summary")
            state = ld.load_json(topic_root / "state.json")
            errors, _ = ld.validate_state(learn_root, topic_root / "state.json", state)
            self.assertEqual(errors, [])
            verification = sd.verify_note_sources(
                learn_root,
                "computer-networking",
                "topics/computer-networking/notes/tcp-handshake.md",
            )
            self.assertTrue(verification["valid"])

    def test_p92_stop_follows_minimum_usable_mental_model(self) -> None:
        note = read(TCP_NOTE)
        before_stop = note[: note.index("## 到这里先停")]
        for required in (
            "为什么还需要客户端再回复一次",
            "消息发出去和对方收到不是同一件事",
            "```text\n客户端",
            "什么时候这个模型有用",
            "网络可达",
        ):
            self.assertIn(required, before_stop)

    def test_p93_tcp_flow_gold_prioritizes_why_process_and_why_not_less(self) -> None:
        note = read(TCP_NOTE)
        positions = [
            note.index("为什么还需要客户端再回复一次"),
            note.index("一次回复为什么还不够"),
            note.index("客户端                                  服务器"),
            note.index("为什么不能只有两次"),
            note.index("## 到这里先停"),
        ]
        self.assertEqual(positions, sorted(positions))

    def test_p94_comparison_gold_forms_tradeoffs_before_table(self) -> None:
        note = read(COMPARISON_NOTE)
        positions = [
            note.index("2 GB 的压缩包"),
            note.index("可靠、有序的字节流"),
            note.index("实时语音"),
            note.index("迟到的旧帧"),
            note.index("用需求做选择"),
            note.index("## 到这里先停"),
            note.index("| 需求 | TCP | UDP |"),
        ]
        self.assertEqual(positions, sorted(positions))

    @unittest.skipUnless(java_tools_available(), "JDK is required for programming regression")
    def test_p95_programming_gold_keeps_incremental_runtime_grounding(self) -> None:
        note = read(PROGRAMMING_NOTE)
        core = note[: note.index("## 到这里先停")]
        self.assertLess(core.index("implements Comparable"), core.index("Comparator.comparing"))
        self.assertLess(core.index("Default price:"), core.index("新需求：搜索页临时按名称"))
        self.assertNotIn("prototype/", core.lower())
        with tempfile.TemporaryDirectory() as raw:
            destination = Path(raw)
            source = destination / JAVA_HARNESS.name
            shutil.copy2(JAVA_HARNESS, source)
            compiled = subprocess.run(
                ["javac", source.name],
                cwd=destination,
                capture_output=True,
                text=True,
                timeout=30,
                check=False,
            )
            self.assertEqual(compiled.returncode, 0, compiled.stderr)
            executed = subprocess.run(
                ["java", "-cp", str(destination), "ComparableComparatorHarness"],
                cwd=destination,
                capture_output=True,
                text=True,
                timeout=30,
                check=False,
            )
        self.assertEqual(executed.returncode, 0, executed.stderr)
        self.assertIn("Default price: [Pen(10), Cable(20), Book(20), Coffee(30)]", executed.stdout)
        self.assertIn("Page by name: [Book(20), Cable(20), Coffee(30), Pen(10)]", executed.stdout)

    def test_p96_integration_complete_prototype_still_runs(self) -> None:
        completed = subprocess.run(
            [sys.executable, str(RAG_PROTOTYPE)],
            cwd=RAG_PROTOTYPE.parent,
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertIn("Retrieved: A teaching example can be ephemeral", completed.stdout)
        guided = read(ROOT / "shared" / "GUIDED_LEARNING.md")
        self.assertIn("Complete Prototype", guided)
        self.assertIn("Integration", guided)

    def test_p97_human_relearn_gate_remains_not_run(self) -> None:
        record = read(HUMAN_GATE)
        protocol = read(PROTOCOL)
        for field in (
            "Original chat available?: NO",
            "Time to understand:",
            "Needed another file?:",
            "Could explain core idea after reading?:",
            "Would voluntarily continue reading?:",
            "Human verdict:",
        ):
            self.assertIn(field, record)
            self.assertIn(field, protocol)
        self.assertIn("Status: **NOT RUN**", record)
        self.assertIn("P97 Human Relearn Gate: NOT RUN", protocol)
        self.assertNotIn("Status: **PASS**", record)


if __name__ == "__main__":
    unittest.main()
