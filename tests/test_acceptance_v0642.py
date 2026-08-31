from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
import shutil
import subprocess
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


FIXTURE_ROOT = ROOT / "tests" / "fixtures" / "v0642"
CASES_PATH = FIXTURE_ROOT / "artifact-selection-cases.json"
GOLD_NOTE = (
    FIXTURE_ROOT
    / "comparable-comparator-gold"
    / "notes"
    / "comparable-comparator.md"
)
JAVA_HARNESS = (
    FIXTURE_ROOT
    / "comparable-comparator-gold"
    / "runtime"
    / "ComparableComparatorHarness.java"
)
JVM_NOTE = FIXTURE_ROOT / "jvm-memory-diagram" / "note.md"
LANGGRAPH_PATH = FIXTURE_ROOT / "langgraph-incremental" / "learning-path.md"
RAG_ROOT = FIXTURE_ROOT / "rag-complete-prototype"
PROTOCOL_PATH = ROOT / "TEST_PROTOCOL_V0.6.4.2.md"
FIXTURE_TIME = "2026-08-20T10:00:00+08:00"


def tree_hash(root: Path) -> str:
    digest = hashlib.sha256()
    if not root.exists():
        return digest.hexdigest()
    for path in sorted(item for item in root.rglob("*") if item.is_file()):
        digest.update(path.relative_to(root).as_posix().encode("utf-8"))
        digest.update(b"\0")
        digest.update(path.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


def java_tools_available() -> bool:
    return shutil.which("javac") is not None and shutil.which("java") is not None


def run_java_harness(destination: Path) -> subprocess.CompletedProcess[str]:
    source = destination / JAVA_HARNESS.name
    shutil.copy2(JAVA_HARNESS, source)
    compiled = subprocess.run(
        ["javac", source.name],
        cwd=destination,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=30,
        check=False,
    )
    if compiled.returncode != 0:
        raise AssertionError(f"javac failed:\n{compiled.stdout}\n{compiled.stderr}")
    return subprocess.run(
        ["java", "-cp", str(destination), "ComparableComparatorHarness"],
        cwd=destination,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=30,
        check=False,
    )


class V0642AcceptanceTests(unittest.TestCase):
    def test_p62_artifact_selection_precedes_implementation_and_has_four_cases(self) -> None:
        cases = json.loads(CASES_PATH.read_text(encoding="utf-8"))["cases"]
        selected = {case["id"]: case["selected_artifact"] for case in cases}
        self.assertEqual(
            selected,
            {
                "comparable-comparator": "incremental_example",
                "langgraph-overview": "incremental_to_complete_prototype",
                "jvm-memory": "diagram_table_then_tiny_example",
                "rag-minimal-demo": "complete_prototype",
            },
        )
        guided = (ROOT / "shared" / "GUIDED_LEARNING.md").read_text(encoding="utf-8")
        start = (ROOT / ".agents" / "skills" / "learn-start" / "SKILL.md").read_text(
            encoding="utf-8"
        )
        explain = (
            ROOT / ".agents" / "skills" / "learn-explain" / "SKILL.md"
        ).read_text(encoding="utf-8")
        for artifact in (
            "Micro Example",
            "Incremental Example",
            "Complete Prototype",
            "Diagram / Table / Analogy",
            "Mixed",
        ):
            self.assertIn(artifact, guided)
        self.assertIn("Artifact Selection", start)
        self.assertIn("Artifact Selection", explain)
        self.assertLess(start.index("Artifact Selection"), start.index("Complete Prototype"))
        self.assertIn("不是用户菜单", guided)

    @unittest.skipUnless(java_tools_available(), "JDK is required for the Java runtime fixture")
    def test_p63_and_p68_micro_example_runs_ephemerally_without_learn_pollution(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            learn_root = root / ".learn"
            learn_root.mkdir()
            (learn_root / "state-sentinel.json").write_text(
                '{"keep": true}\n', encoding="utf-8"
            )
            before = tree_hash(learn_root)
            runtime_path = root / "ephemeral-runtime"
            runtime_path.mkdir()
            completed = run_java_harness(runtime_path)
            self.assertEqual(completed.returncode, 0, completed.stderr)
            self.assertIn(
                "Page by name: [Book(20), Cable(20), Coffee(30), Pen(10)]",
                completed.stdout,
            )
            shutil.rmtree(runtime_path)
            self.assertFalse(runtime_path.exists())
            self.assertEqual(tree_hash(learn_root), before)
            self.assertNotIn(str(runtime_path), (learn_root / "state-sentinel.json").read_text())

    def test_p64_p70_p71_and_p72_comparable_core_is_requirement_driven(self) -> None:
        note = GOLD_NOTE.read_text(encoding="utf-8")
        step_one = note[note.index("### Step 1") : note.index("### Step 2")]
        core = note[note.index("## Level 1") : note.index("## Core Stop Point")]
        after_core = note[note.index("## 按需继续") :]
        self.assertNotIn("Comparator", step_one)
        self.assertLess(note.index("新需求：这个页面临时按名称"), note.index("Comparator.comparing"))
        for excluded in (
            "reversed",
            "thenComparing",
            "TreeSet",
            "TreeMap",
            "nullsLast",
            "anonymous",
            "overflow",
            "equals consistency",
        ):
            self.assertNotIn(excluded, core)
            self.assertIn(excluded, after_core)
        self.assertIn("本轮深度：`interview`", note)
        self.assertIn("最低可用模型", core)
        self.assertIn("旧方案不足", core)

    def test_p65_and_p73_core_has_no_navigation_tax(self) -> None:
        note = GOLD_NOTE.read_text(encoding="utf-8")
        core = note[note.index("## Level 1") : note.index("## Core Stop Point")]
        for navigation in ("../prototype", "prototype/", "行号", "打开文件", "先打开"):
            self.assertNotIn(navigation, core)
        self.assertIn("record Product", core)
        self.assertIn("Collections.sort", core)
        self.assertIn("Comparator.comparing", core)

    def test_p66_rag_integration_keeps_a_complete_runnable_prototype(self) -> None:
        artifact = (RAG_ROOT / "artifact.md").read_text(encoding="utf-8")
        prototype = RAG_ROOT / "prototype" / "rag_demo.py"
        self.assertIn("教学载体：Complete Prototype", artifact)
        self.assertTrue(prototype.is_file())
        completed = subprocess.run(
            [sys.executable, str(prototype)],
            cwd=prototype.parent,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=30,
            check=False,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertIn("Retrieved: A teaching example can be ephemeral", completed.stdout)
        self.assertIn("Grounded answer:", completed.stdout)

    def test_p67_jvm_memory_is_diagram_first_without_a_prototype(self) -> None:
        note = JVM_NOTE.read_text(encoding="utf-8")
        self.assertLess(note.index("```text"), note.index("| 问题 |"))
        self.assertLess(note.index("| 问题 |"), note.index("```java"))
        self.assertNotIn("prototype/", note.lower())
        self.assertFalse((JVM_NOTE.parent / "prototype").exists())
        self.assertIn("不需要 durable Prototype", note)

    def test_p69_durable_decision_does_not_expand_machine_state(self) -> None:
        guided = (ROOT / "shared" / "GUIDED_LEARNING.md").read_text(encoding="utf-8")
        state_schema = (ROOT / "shared" / "STATE_SCHEMA.md").read_text(encoding="utf-8")
        self.assertIn("ephemeral → durable", guided)
        for criterion in ("Practice", "多个 Concept", "Integration", "用户明确"):
            self.assertIn(criterion, guided)
        self.assertIsNone(re.search(r'"teaching_artifact"\s*:', state_schema))
        self.assertIn("临时路径", state_schema)

    def test_p74_and_p75_framework_build_grows_continuously(self) -> None:
        path = LANGGRAPH_PATH.read_text(encoding="utf-8")
        positions = [
            path.index("## Step 1 — State"),
            path.index("## Step 2 — + Node"),
            path.index("## Step 3 — + Edge"),
            path.index("## Step 4 — + invoke"),
            path.index("## Step 5 — Complete Graph"),
        ]
        self.assertEqual(positions, sorted(positions))
        self.assertIn("不在每个 Step 等待用户回复", path)

    def test_p76_v0641_migration_preserves_note_and_prototype_bytes(self) -> None:
        old_fixture = ROOT / "tests" / "fixtures" / "v0641" / "comparable-comparator"
        with tempfile.TemporaryDirectory() as raw:
            learn_root = Path(raw) / ".learn"
            topic_root = learn_root / "topics" / "java"
            note = topic_root / "notes" / "comparable-comparator.md"
            prototype = topic_root / "prototype" / "SortingDemo.java"
            note.parent.mkdir(parents=True)
            prototype.parent.mkdir(parents=True)
            shutil.copy2(old_fixture / "notes" / note.name, note)
            shutil.copy2(old_fixture / "prototype" / prototype.name, prototype)
            before = (note.read_bytes(), prototype.read_bytes())
            ld.write_json_atomic(
                topic_root / "state.json",
                {
                    "schema_version": "0.6.4.1-alpha",
                    "topic": "Java",
                    "slug": "java",
                    "category": "programming",
                    "created_at": FIXTURE_TIME,
                    "updated_at": FIXTURE_TIME,
                    "current_mode": "select",
                    "teaching_strategy": None,
                    "survey": {
                        "prototype_status": "passed",
                        "prototype_path": "topics/java/prototype",
                    },
                    "overview_path": None,
                    "learning_path_path": None,
                    "concepts": [
                        {
                            "id": "comparable-comparator",
                            "note_path": "topics/java/notes/comparable-comparator.md",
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
            migrated = ld.load_json(topic_root / "state.json")
            self.assertEqual(migrated["schema_version"], ld.SCHEMA_VERSION)
            self.assertNotIn("teaching_artifact", migrated)
            self.assertEqual((note.read_bytes(), prototype.read_bytes()), before)
            backups = list((learn_root / "backups").glob("migration-to-0.6.4.4.1-*"))
            self.assertEqual(len(backups), 1)

    @unittest.skipUnless(java_tools_available(), "JDK is required for the Java gold fixture")
    def test_p77_comparable_gold_standard_runs_and_has_citation_closure(self) -> None:
        note = GOLD_NOTE.read_text(encoding="utf-8")
        core = note[note.index("## Level 1") : note.index("## Core Stop Point")]
        self.assertLess(core.index("Comparable"), core.index("Comparator"))
        self.assertNotIn("Prototype", core)
        with tempfile.TemporaryDirectory() as raw:
            completed = run_java_harness(Path(raw))
        self.assertEqual(completed.returncode, 0, completed.stderr)
        lines = completed.stdout.strip().splitlines()
        price_desc = next(line for line in lines if line.startswith("Price desc: "))
        tie_break = next(line for line in lines if line.startswith("Price desc then name: "))
        self.assertNotEqual(price_desc.removeprefix("Price desc: "), tie_break.removeprefix("Price desc then name: "))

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
            specs = (
                ("Comparable", "https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/Comparable.html"),
                ("Comparator", "https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/Comparator.html"),
                ("List.sort", "https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/List.html#sort(java.util.Comparator)"),
                ("Integer.compare", "https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/Integer.html#compare(int,int)"),
            )
            for title, url in specs:
                sd.register_source(
                    learn_root,
                    "java",
                    title=title,
                    source_type="official_api",
                    authority="official_api",
                    url=url,
                    checked=True,
                )
            target = topic_root / "notes" / GOLD_NOTE.name
            target.parent.mkdir(parents=True)
            target.write_text(note, encoding="utf-8")
            verification = sd.verify_note_sources(
                learn_root, "java", "topics/java/notes/comparable-comparator.md"
            )
            self.assertTrue(verification["valid"])
            self.assertEqual(
                verification["verified_source_ids"], ["S001", "S002", "S003", "S004"]
            )

    def test_p78_remains_an_explicit_human_only_gate(self) -> None:
        protocol = PROTOCOL_PATH.read_text(encoding="utf-8")
        for number in range(62, 79):
            self.assertIn(f"## P{number} —", protocol)
        self.assertIn("## P78 — Human Friction Test（人工，主门禁）", protocol)
        self.assertIn("不能宣称 P78 通过", protocol)


if __name__ == "__main__":
    unittest.main()
