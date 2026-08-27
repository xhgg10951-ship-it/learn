from __future__ import annotations

import copy
import shutil
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT_DIR = ROOT / "shared" / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))

import learning_data as ld  # noqa: E402
import source_data as sd  # noqa: E402


FIXTURE_TIME = "2026-08-20T10:00:00+08:00"


def make_topic(root: Path, topic_id: str = "python") -> Path:
    learn_root = root / ".learn"
    topic_root = learn_root / "topics" / topic_id
    topic_root.mkdir(parents=True)
    state = {
        "schema_version": ld.SCHEMA_VERSION,
        "topic": topic_id.title(),
        "slug": topic_id,
        "category": "programming",
        "created_at": FIXTURE_TIME,
        "updated_at": FIXTURE_TIME,
        "overview_path": None,
        "learning_path_path": None,
        "teaching_strategy": None,
        "survey": {},
        "concepts": [],
        "deferred_topics": [],
        "completed_deep_dives": [],
        "weak_areas": [],
        "practice_records": [],
        "review_records": [],
        "pending_review": None,
        "next_action": None,
    }
    ld.write_json_atomic(topic_root / "state.json", state)
    return learn_root


def add_local_source(learn_root: Path, topic_id: str, text: str) -> dict[str, object]:
    material = (
        learn_root
        / "topics"
        / topic_id
        / "sources"
        / "materials"
        / "guide.md"
    )
    material.parent.mkdir(parents=True, exist_ok=True)
    material.write_text(text, encoding="utf-8")
    return sd.register_source(
        learn_root,
        topic_id,
        title="Official Guide Fixture",
        source_type="markdown",
        authority="official_docs",
        relative_path=material.relative_to(learn_root).as_posix(),
        status="current",
        checked=True,
    )


def make_grounded_package(root: Path) -> Path:
    learn_root = make_topic(root)
    topic_root = learn_root / "topics" / "python"
    source_result = add_local_source(
        learn_root,
        "python",
        "A closure retains access to lexical variables after the outer call returns.",
    )
    source_id = source_result["source"]["source_id"]  # type: ignore[index]
    checked_at = source_result["source"]["last_checked_at"]  # type: ignore[index]
    sd.build_source_index(learn_root, "python")

    note = topic_root / "notes" / "closure.md"
    note.parent.mkdir(parents=True, exist_ok=True)
    note.write_text(
        """# Closure

# Part A — 快速复习

闭包会保留对词法变量的访问。[S001]

# Part B — 详细学习

## 为什么存在

外层调用结束后，内部函数仍可能需要读取其词法环境。Sources: [S001]

## Sources

- [S001] Official Guide Fixture
  - authority: official_docs
  - supports: 闭包与词法变量的核心关系
  - evidence-anchor: `retains access to lexical variables`
""",
        encoding="utf-8",
    )
    overview = topic_root / "OVERVIEW.md"
    overview.write_text(
        "# Python\n\n## 知识树 / Learning Map\n\n- [Closure](notes/closure.md)\n",
        encoding="utf-8",
    )
    practice = topic_root / "practice" / "fixture" / "README.md"
    practice.parent.mkdir(parents=True, exist_ok=True)
    practice.write_text("fixture practice evidence\n", encoding="utf-8")
    review = topic_root / "reviews" / "fixture.md"
    review.parent.mkdir(parents=True, exist_ok=True)
    review.write_text("fixture review evidence\n", encoding="utf-8")

    state_path = topic_root / "state.json"
    state = ld.load_json(state_path)
    state.update(
        {
            "overview_path": "topics/python/OVERVIEW.md",
            "survey": {
                "source_verification": {
                    "status": "done",
                    "checked_at": checked_at,
                    "source_ids": [source_id],
                    "freshness": "verified",
                },
                "conceptual_preload_status": "done",
                "prototype_status": "not_applicable",
                "knowledge_map_status": "ready",
            },
            "concepts": [
                {
                    "id": "closure",
                    "name": "Closure",
                    "priority": "high",
                    "exposure": "seen",
                    "learning_status": "working",
                    "value_signals": {"project": "high"},
                    "important_errors": [],
                    "note_path": "topics/python/notes/closure.md",
                    "source_grounding": {
                        "status": "verified",
                        "source_ids": [source_id],
                        "last_verified_at": checked_at,
                    },
                    "review_schedule": None,
                }
            ],
            "practice_records": [
                {
                    "path": "topics/python/practice/fixture/README.md",
                    "concept_id": "closure",
                    "date": "2026-08-20",
                }
            ],
            "review_records": [
                {
                    "path": "topics/python/reviews/fixture.md",
                    "covered_concepts": ["closure"],
                    "date": "2026-08-20",
                }
            ],
        }
    )
    ld.write_json_atomic(state_path, state)
    index = ld.build_index(None, [(state_path, state)], ld.real_now(), activate="python")
    index, _ = ld.finalize_index_timestamp(None, index, ld.real_now())
    ld.write_json_atomic(learn_root / "index.json", index)
    return learn_root


class V063AcceptanceTests(unittest.TestCase):
    def test_p23_registry_persistence_and_p25_reuse_are_topic_scoped(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            python_root = make_topic(root, "python")
            java_state = python_root / "topics" / "java" / "state.json"
            java_state.parent.mkdir(parents=True)
            java_payload = copy.deepcopy(ld.load_json(python_root / "topics" / "python" / "state.json"))
            java_payload.update({"topic": "Java", "slug": "java"})
            ld.write_json_atomic(java_state, java_payload)

            first = sd.register_source(
                python_root,
                "python",
                title="Python Docs",
                source_type="official_docs",
                authority="official_docs",
                url="https://docs.python.org/3/reference/compound_stmts.html#function",
                status="current",
                checked=True,
            )
            reused = sd.register_source(
                python_root,
                "python",
                title="Renamed Python Docs",
                source_type="official_docs",
                authority="official_docs",
                url="HTTPS://DOCS.PYTHON.ORG:443/3/reference/compound_stmts.html#ignored",
                status="current",
                checked=False,
            )
            java = sd.register_source(
                python_root,
                "java",
                title="Java Docs",
                source_type="official_docs",
                authority="official_docs",
                url="https://docs.oracle.com/en/java/",
                status="current",
                checked=True,
            )

            self.assertEqual(first["source"]["source_id"], reused["source"]["source_id"])  # type: ignore[index]
            self.assertEqual(java["source"]["source_id"], "S001")  # type: ignore[index]
            python_registry, _ = sd.load_registry(python_root, "python")
            java_registry, _ = sd.load_registry(python_root, "java")
            self.assertEqual(len(python_registry["sources"]), 1)  # type: ignore[index]
            self.assertNotEqual(
                python_registry["sources"][0]["url"],  # type: ignore[index]
                java_registry["sources"][0]["url"],  # type: ignore[index]
            )

    def test_p24_grounded_explain_and_p31_citation_integrity(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            learn_root = make_grounded_package(Path(raw))
            valid = sd.verify_note_sources(
                learn_root, "python", "topics/python/notes/closure.md"
            )
            self.assertTrue(valid["valid"])
            self.assertEqual(valid["verified_source_ids"], ["S001"])

            bad_note = learn_root / "topics" / "python" / "notes" / "bad.md"
            bad_note.write_text(
                "# Bad\n\nUnsupported canonical claim. Sources: [S999]\n\n"
                "## Sources\n\n- [S999] Missing\n",
                encoding="utf-8",
            )
            invalid = sd.verify_note_sources(
                learn_root, "python", "topics/python/notes/bad.md"
            )
            self.assertFalse(invalid["valid"])
            self.assertTrue(any("not registered" in item for item in invalid["errors"]))

    def test_p26_incremental_refresh_rebuilds_only_changed_source(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            learn_root = make_topic(Path(raw))
            first = add_local_source(learn_root, "python", "alpha evidence")
            second_path = (
                learn_root / "topics" / "python" / "sources" / "materials" / "second.md"
            )
            second_path.write_text("beta evidence", encoding="utf-8")
            second = sd.register_source(
                learn_root,
                "python",
                title="Second",
                source_type="markdown",
                authority="user_provided",
                relative_path=second_path.relative_to(learn_root).as_posix(),
                status="current",
                checked=True,
            )
            sd.build_source_index(learn_root, "python")
            first_id = first["source"]["source_id"]  # type: ignore[index]
            second_id = second["source"]["source_id"]  # type: ignore[index]
            second_path.write_text("beta evidence changed", encoding="utf-8")

            result = sd.build_source_index(learn_root, "python")
            self.assertEqual(result["rebuilt_source_ids"], [second_id])
            self.assertEqual(result["skipped_source_ids"], [first_id])

    def test_p27_source_change_does_not_rewrite_note_or_change_log(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            learn_root = make_grounded_package(Path(raw))
            note = learn_root / "topics" / "python" / "notes" / "closure.md"
            before_revision = ld.file_revision(note)
            before_text = note.read_text(encoding="utf-8")
            material = (
                learn_root / "topics" / "python" / "sources" / "materials" / "guide.md"
            )
            material.write_text(
                "Formatting changed. A closure retains access to lexical variables after the outer call returns.",
                encoding="utf-8",
            )

            result = sd.build_source_index(learn_root, "python")
            registry, _ = sd.load_registry(learn_root, "python")
            self.assertEqual(result["rebuilt_source_ids"], ["S001"])
            self.assertEqual(registry["sources"][0]["status"], "changed")  # type: ignore[index]
            self.assertEqual(ld.file_revision(note), before_revision)
            self.assertEqual(note.read_text(encoding="utf-8"), before_text)
            self.assertNotIn("Change Log", before_text)

    def test_p28_obsolescence_needs_source_evidence_before_note_change(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            learn_root = make_grounded_package(Path(raw))
            note = learn_root / "topics" / "python" / "notes" / "closure.md"
            before = ld.file_revision(note)
            material = (
                learn_root / "topics" / "python" / "sources" / "materials" / "guide.md"
            )
            material.write_text(
                "old_api is deprecated in version 3; use new_api for current projects.",
                encoding="utf-8",
            )

            sd.build_source_index(learn_root, "python")
            verification = sd.verify_note_sources(
                learn_root, "python", "topics/python/notes/closure.md"
            )
            explain_contract = (
                ROOT / ".agents" / "skills" / "learn-explain" / "SKILL.md"
            ).read_text(encoding="utf-8")
            self.assertFalse(verification["valid"])
            self.assertTrue(any("changed" in item for item in verification["unresolved"]))
            self.assertEqual(ld.file_revision(note), before)
            self.assertIn("知识变化才最小更新", explain_contract)
            self.assertIn("有真实 legacy 价值时才归档", explain_contract)

    def test_p29_unsupported_claim_and_p33_survey_speed_are_explicit(self) -> None:
        explain = (
            ROOT / ".agents" / "skills" / "learn-explain" / "SKILL.md"
        ).read_text(encoding="utf-8")
        start = (
            ROOT / ".agents" / "skills" / "learn-start" / "SKILL.md"
        ).read_text(encoding="utf-8")
        self.assertIn("Outside verified sources", explain)
        self.assertIn("默认不写入 Part A/B", explain)
        self.assertIn("通常 1～3 个 Evidence Sources", start)
        self.assertIn("START 不是完整研究任务", start)
        self.assertLess(start.index("Source Verification"), start.index("Conceptual Preload"))

    def test_p30_conflict_is_representable_and_blocks_review_judgment(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            learn_root = make_grounded_package(Path(raw))
            second = sd.register_source(
                learn_root,
                "python",
                title="Conflicting Current Guide",
                source_type="official_docs",
                authority="official_docs",
                url="https://example.com/conflicting-guide",
                status="current",
                checked=True,
            )
            state_path = learn_root / "topics" / "python" / "state.json"
            state = ld.load_json(state_path)
            state["concepts"][0]["source_grounding"] = {
                "status": "conflicted",
                "source_ids": ["S001", second["source"]["source_id"]],  # type: ignore[index]
                "last_verified_at": None,
            }
            ld.write_json_atomic(state_path, state)
            errors, _ = ld.validate_all(learn_root)
            review = (
                ROOT / ".agents" / "skills" / "learn-review" / "SKILL.md"
            ).read_text(encoding="utf-8")
            self.assertEqual(errors, [])
            self.assertIn("Sources 冲突", review)
            self.assertIn("暂停无法公平评分", review)
            self.assertIn("原样保留", review)

    def test_p32_offline_recovery_and_p34_portability(self) -> None:
        with tempfile.TemporaryDirectory() as raw_a, tempfile.TemporaryDirectory() as raw_b:
            original = make_grounded_package(Path(raw_a))
            copied = Path(raw_b) / ".learn"
            shutil.copytree(original, copied)

            learning_errors, _ = ld.validate_all(copied)
            registry, _ = sd.load_registry(copied, "python")
            source_errors, _ = sd.validate_registry(copied, "python", registry)
            verification = sd.verify_note_sources(
                copied, "python", "topics/python/notes/closure.md"
            )
            search = sd.search_source_index(copied, "python", "lexical variables")
            self.assertEqual(learning_errors, [])
            self.assertEqual(source_errors, [])
            self.assertTrue(verification["valid"])
            self.assertTrue(search)
            self.assertEqual(ld.load_json(copied / "index.json")["active_topic"], "python")
            self.assertTrue((copied / "topics" / "python" / "practice" / "fixture" / "README.md").is_file())
            self.assertTrue((copied / "topics" / "python" / "reviews" / "fixture.md").is_file())


if __name__ == "__main__":
    unittest.main()
