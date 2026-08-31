from __future__ import annotations

import argparse
import copy
import io
import json
import os
import sys
import tempfile
import unittest
from unittest import mock
from contextlib import redirect_stdout
from datetime import datetime, timedelta, timezone
from pathlib import Path


SCRIPT_DIR = Path(__file__).resolve().parents[1] / "shared" / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))

import learning_data as ld  # noqa: E402


REAL_OLD_TIME = "2026-08-20T10:00:00+08:00"


def heading_path(*parts: tuple[int, str]) -> list[dict[str, object]]:
    return [{"level": level, "title": title} for level, title in parts]


class LearningHomeDiscoveryTests(unittest.TestCase):
    def test_explicit_and_local_override_configured_learning_home(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            configured = root / "personal" / ".learn"
            configured.mkdir(parents=True)
            local = root / "project" / ".learn"
            local.mkdir(parents=True)
            explicit = root / "special" / ".learn"
            explicit.mkdir(parents=True)
            with mock.patch.dict(os.environ, {"LEARN_HOME": str(configured)}):
                found, method = ld.discover_learn_root(None, str(local.parent), 8)
                self.assertEqual(found, local.resolve())
                self.assertEqual(method, "current")
                found, method = ld.discover_learn_root(str(explicit), str(local.parent), 8)
                self.assertEqual(found, explicit.resolve())
                self.assertEqual(method, "explicit")

    def test_environment_and_machine_config_are_machine_local_fallbacks(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            configured = root / "personal" / ".learn"
            configured.mkdir(parents=True)
            unrelated = root / "project"
            unrelated.mkdir()
            config_path = root / "machine-config.json"
            config_path.write_text(
                json.dumps({"learn_home": str(configured)}), encoding="utf-8"
            )
            environment = {
                "LEARN_CONFIG_PATH": str(config_path),
                "LEARN_HOME": "",
            }
            with mock.patch.dict(os.environ, environment):
                found, method = ld.discover_learn_root(None, str(unrelated), 0)
            self.assertEqual(found, configured.resolve())
            self.assertEqual(method, "machine-config")

    def test_missing_home_never_creates_a_silent_second_repository(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            missing_config = root / "missing-config.json"
            with mock.patch.dict(
                os.environ,
                {"LEARN_HOME": "", "LEARN_CONFIG_PATH": str(missing_config)},
            ):
                with self.assertRaises(ld.LearnDataError):
                    ld.discover_learn_root(None, str(root), 0)
            self.assertFalse((root / ".learn").exists())


class ThreeWayJsonMergeTests(unittest.TestCase):
    def base_state(self) -> dict[str, object]:
        return {
            "created_at": REAL_OLD_TIME,
            "updated_at": REAL_OLD_TIME,
            "unknown_top": {"keep": True},
            "concepts": [
                {
                    "id": "closure",
                    "learning_status": "working",
                    "important_errors": [{"error": "old"}],
                },
                {
                    "id": "decorator",
                    "learning_status": "working",
                    "important_errors": [],
                },
            ],
            "practice_records": [],
            "completed_deep_dives": [],
        }

    def test_disjoint_concept_changes_merge_and_unknown_fields_survive(self) -> None:
        base = self.base_state()
        current = copy.deepcopy(base)
        desired = copy.deepcopy(base)
        current["concepts"][0]["learning_status"] = "strong"  # type: ignore[index]
        desired["concepts"][1]["learning_status"] = "weak"  # type: ignore[index]
        desired.pop("unknown_top")

        merged = ld.merge_three_way(base, current, desired)

        by_id = {item["id"]: item for item in merged["concepts"]}
        self.assertEqual(by_id["closure"]["learning_status"], "strong")
        self.assertEqual(by_id["decorator"]["learning_status"], "weak")
        self.assertEqual(merged["unknown_top"], {"keep": True})

    def test_same_scalar_change_reports_conflict(self) -> None:
        base = self.base_state()
        current = copy.deepcopy(base)
        desired = copy.deepcopy(base)
        current["concepts"][0]["learning_status"] = "strong"  # type: ignore[index]
        desired["concepts"][0]["learning_status"] = "weak"  # type: ignore[index]

        with self.assertRaises(ld.MergeConflict):
            ld.merge_three_way(base, current, desired)

    def test_important_errors_are_deduplicated_append_only(self) -> None:
        base = self.base_state()
        current = copy.deepcopy(base)
        desired = copy.deepcopy(base)
        current["concepts"][0]["important_errors"].append({"error": "from-a"})  # type: ignore[index]
        desired["concepts"][0]["important_errors"].append({"error": "from-b"})  # type: ignore[index]

        merged = ld.merge_three_way(base, current, desired)
        errors = merged["concepts"][0]["important_errors"]
        self.assertEqual(errors, [{"error": "old"}, {"error": "from-a"}, {"error": "from-b"}])

        replacement = copy.deepcopy(base)
        replacement["concepts"][0]["important_errors"] = [{"error": "new-only"}]  # type: ignore[index]
        with self.assertRaises(ld.MergeConflict):
            ld.merge_three_way(base, base, replacement)

    def test_keyed_records_update_without_losing_concurrent_append(self) -> None:
        base = self.base_state()
        base["practice_records"] = [
            {"path": "topics/python/practice/a", "result": None}
        ]
        current = copy.deepcopy(base)
        desired = copy.deepcopy(base)
        current["practice_records"].append(  # type: ignore[union-attr]
            {"path": "topics/python/practice/b", "result": None}
        )
        desired["practice_records"][0]["result"] = "passed"  # type: ignore[index]

        merged = ld.merge_three_way(base, current, desired)
        by_path = {item["path"]: item for item in merged["practice_records"]}
        self.assertEqual(by_path["topics/python/practice/a"]["result"], "passed")
        self.assertIn("topics/python/practice/b", by_path)

    def test_two_stale_candidates_commit_disjoint_concepts_without_loss(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            learn_root = root / ".learn"
            learn_root.mkdir()
            base = self.base_state()
            target = learn_root / "state.json"
            base_file = root / "base.json"
            candidate_a_file = root / "candidate-a.json"
            candidate_b_file = root / "candidate-b.json"
            ld.write_json_atomic(target, base)
            ld.write_json_atomic(base_file, base)
            candidate_a = copy.deepcopy(base)
            candidate_b = copy.deepcopy(base)
            candidate_a["concepts"][0]["learning_status"] = "strong"  # type: ignore[index]
            candidate_b["concepts"][1]["learning_status"] = "weak"  # type: ignore[index]
            ld.write_json_atomic(candidate_a_file, candidate_a)
            ld.write_json_atomic(candidate_b_file, candidate_b)

            common = {
                "learn_root": str(learn_root),
                "start": None,
                "max_parent_levels": 8,
                "path": "state.json",
                "base_file": str(base_file),
                "create": False,
            }
            with redirect_stdout(io.StringIO()):
                ld.command_commit_json(
                    argparse.Namespace(
                        **common, candidate_file=str(candidate_a_file)
                    )
                )
                ld.command_commit_json(
                    argparse.Namespace(
                        **common, candidate_file=str(candidate_b_file)
                    )
                )
            committed = ld.load_json(target)
            by_id = {item["id"]: item for item in committed["concepts"]}
            self.assertEqual(by_id["closure"]["learning_status"], "strong")
            self.assertEqual(by_id["decorator"]["learning_status"], "weak")
            self.assertEqual(committed["unknown_top"], {"keep": True})


class SystemTimeTests(unittest.TestCase):
    def test_literal_system_time_is_rejected_and_token_is_resolved(self) -> None:
        base = {"created_at": REAL_OLD_TIME, "records": []}
        fake = {
            "created_at": REAL_OLD_TIME,
            "records": [{"completed_at": "2020-01-01T00:00:00+00:00"}],
        }
        with self.assertRaises(ld.LearnDataError):
            ld.validate_system_time_changes(base, fake)

        candidate = {
            "created_at": REAL_OLD_TIME,
            "records": [{"completed_at": {"$learn_time": "iso"}}],
        }
        ld.validate_system_time_changes(base, candidate)
        moment = datetime(2026, 8, 26, 12, 30, tzinfo=timezone(timedelta(hours=8)))
        resolved = ld.resolve_time_tokens(candidate, moment)
        self.assertEqual(resolved["records"][0]["completed_at"], "2026-08-26T12:30:00+08:00")

    def test_time_values_use_iso_week_year(self) -> None:
        moment = datetime(2026, 1, 1, 8, 0, tzinfo=timezone.utc)
        values = ld.time_values(moment)
        self.assertEqual(values["week_year"], 2026)
        self.assertEqual(values["week"], "W01")
        self.assertEqual(values["journal_path"], "journals/2026/W01.md")

    def test_commit_json_enforces_tokens_and_stamps_updated_at(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            learn_root = root / ".learn"
            learn_root.mkdir()
            target = learn_root / "state.json"
            base = {
                "created_at": REAL_OLD_TIME,
                "updated_at": REAL_OLD_TIME,
                "completed_deep_dives": [],
            }
            ld.write_json_atomic(target, base)
            base_file = root / "base.json"
            candidate_file = root / "candidate.json"
            ld.write_json_atomic(base_file, base)
            fake = copy.deepcopy(base)
            fake["completed_deep_dives"].append(
                {"concept_id": "x", "completed_at": "2020-01-01T00:00:00+00:00"}
            )
            ld.write_json_atomic(candidate_file, fake)
            args = argparse.Namespace(
                learn_root=str(learn_root),
                start=None,
                max_parent_levels=8,
                path="state.json",
                base_file=str(base_file),
                candidate_file=str(candidate_file),
                create=False,
            )
            with self.assertRaises(ld.LearnDataError):
                with redirect_stdout(io.StringIO()):
                    ld.command_commit_json(args)

            candidate = copy.deepcopy(base)
            candidate["completed_deep_dives"].append(
                {"concept_id": "x", "completed_at": {"$learn_time": "iso"}}
            )
            ld.write_json_atomic(candidate_file, candidate)
            with redirect_stdout(io.StringIO()):
                self.assertEqual(ld.command_commit_json(args), 0)
            committed = ld.load_json(target)
            self.assertNotEqual(committed["updated_at"], REAL_OLD_TIME)
            self.assertIsNotNone(ld.parse_timestamp(committed["updated_at"]))
            self.assertIsNotNone(
                ld.parse_timestamp(committed["completed_deep_dives"][0]["completed_at"])
            )


class MarkdownMergeTests(unittest.TestCase):
    def setUp(self) -> None:
        self.note = """# Decorator

# Part A — 快速复习

## 核心机制

旧机制。

# Part C — 我的学习证据

## 我的自定义笔记

这段不允许 AI 删除。

## 相关代码

```python
# 这是代码，不是标题
## 也不是标题
print("ok")
```
"""

    def section(self, text: str, path: list[dict[str, object]]) -> dict[str, object]:
        normalized = ld.normalize_markdown_path(path)
        _, sections = ld.parse_markdown_sections(text)
        found = ld.find_markdown_section(sections, normalized)
        self.assertIsNotNone(found)
        return found  # type: ignore[return-value]

    def test_precise_update_preserves_custom_section_and_fenced_headings(self) -> None:
        mechanism_path = heading_path((1, "Part A — 快速复习"), (2, "核心机制"))
        mechanism = self.section(self.note, mechanism_path)
        spec = {
            "document_title": "Decorator",
            "sections": [
                {
                    "path": mechanism_path,
                    "mode": "replace",
                    "expected_sha256": ld.markdown_body_hash(mechanism["body"]),
                    "content": "新机制。",
                },
                {
                    "path": heading_path((1, "Part B — 详细学习"), (2, "完整示例")),
                    "mode": "replace",
                    "expected_sha256": None,
                    "content": "一个可独立理解的示例。",
                },
            ],
        }
        merged, changed = ld.apply_markdown_updates(self.note, spec, ld.real_now())

        self.assertIn("新机制。", merged)
        self.assertIn("一个可独立理解的示例。", merged)
        self.assertIn("这段不允许 AI 删除。", merged)
        self.assertIn("## 也不是标题", merged)
        self.assertEqual(len(changed), 2)
        _, sections = ld.parse_markdown_sections(merged)
        titles = [section["title"] for section in sections]
        self.assertNotIn("也不是标题", titles)

    def test_unrelated_concurrent_change_rebases_but_target_change_conflicts(self) -> None:
        mechanism_path = heading_path((1, "Part A — 快速复习"), (2, "核心机制"))
        mechanism = self.section(self.note, mechanism_path)
        spec = {
            "document_title": "Decorator",
            "sections": [
                {
                    "path": mechanism_path,
                    "mode": "replace",
                    "expected_sha256": ld.markdown_body_hash(mechanism["body"]),
                    "content": "候选机制。",
                }
            ],
        }
        unrelated = self.note.replace("这段不允许 AI 删除。", "这段由用户并发补充。")
        rebased, _ = ld.apply_markdown_updates(unrelated, spec, ld.real_now())
        self.assertIn("这段由用户并发补充。", rebased)
        self.assertIn("候选机制。", rebased)

        conflicting = self.note.replace("旧机制。", "另一会话的新机制。")
        with self.assertRaises(ld.MergeConflict):
            ld.apply_markdown_updates(conflicting, spec, ld.real_now())

    def test_append_unique_does_not_duplicate(self) -> None:
        path = heading_path((1, "Part C — 我的学习证据"), (2, "Sources"))
        spec = {
            "document_title": "Decorator",
            "sections": [
                {"path": path, "mode": "append_unique", "content": "- Official docs"}
            ],
        }
        once, _ = ld.apply_markdown_updates(self.note, spec, ld.real_now())
        twice, changed = ld.apply_markdown_updates(once, spec, ld.real_now())
        self.assertEqual(once, twice)
        self.assertEqual(changed, [])
        self.assertEqual(twice.count("- Official docs"), 1)


class AtomicRevisionTests(unittest.TestCase):
    def test_stale_revision_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            path = Path(raw) / "value.json"
            first = ld.write_json_atomic(path, {"value": 1})
            second = ld.write_json_atomic(path, {"value": 2}, expected_revision=first)
            self.assertNotEqual(first, second)
            with self.assertRaises(ld.RevisionConflict):
                ld.write_json_atomic(path, {"value": 3}, expected_revision=first)
            self.assertEqual(ld.load_json(path), {"value": 2})


class LearningEvidenceValidationTests(unittest.TestCase):
    def make_state(self, root: Path) -> tuple[Path, Path, dict[str, object]]:
        learn_root = root / ".learn"
        state_path = learn_root / "topics" / "python" / "state.json"
        state_path.parent.mkdir(parents=True)
        ld.write_json_atomic(
            state_path.parent / "sources" / "registry.json",
            {
                "schema_version": ld.SCHEMA_VERSION,
                "topic_id": "python",
                "created_at": REAL_OLD_TIME,
                "updated_at": REAL_OLD_TIME,
                "sources": [],
            },
        )
        state: dict[str, object] = {
            "schema_version": ld.SCHEMA_VERSION,
            "topic": "Python",
            "slug": "python",
            "category": "programming",
            "created_at": REAL_OLD_TIME,
            "updated_at": REAL_OLD_TIME,
            "overview_path": None,
            "learning_path_path": None,
            "concepts": [
                {
                    "id": "types",
                    "learning_status": "working",
                    "confidence": "unknown",
                    "important_errors": [],
                    "value_signals": {},
                    "source_grounding": {
                        "status": "unverified",
                        "source_ids": [],
                        "last_verified_at": None,
                    },
                    "learning_evidence": {
                        "teaching_delivery": "delivered",
                        "understanding": "unverified",
                        "practice": "none",
                        "review": "none",
                        "updated_at": REAL_OLD_TIME,
                    },
                    "tutorial_quality": {
                        "structural_status": "passed",
                        "self_sufficiency_status": "candidate",
                        "human_validation": {
                            "status": "not_tested",
                            "method": None,
                            "validated_at": None,
                            "evidence_path": None,
                        },
                        "scope": "Types basics",
                        "checked_at": REAL_OLD_TIME,
                        "missing": [],
                    },
                    "tutorial_issues": [],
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
        }
        return learn_root, state_path, state

    def test_delivery_only_state_cannot_claim_medium_confidence(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            learn_root, state_path, state = self.make_state(Path(raw))
            errors, _ = ld.validate_state(learn_root, state_path, state)
            self.assertEqual(errors, [])
            state["concepts"][0]["confidence"] = "medium"  # type: ignore[index]
            errors, _ = ld.validate_state(learn_root, state_path, state)
            self.assertTrue(any("confidence medium needs demonstrated" in error for error in errors))

    def test_human_validation_requires_real_method_and_time(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            learn_root, state_path, state = self.make_state(Path(raw))
            validation = state["concepts"][0]["tutorial_quality"]["human_validation"]  # type: ignore[index]
            validation["status"] = "passed"
            errors, _ = ld.validate_state(learn_root, state_path, state)
            self.assertTrue(any("tested human validation needs method" in error for error in errors))
            self.assertTrue(any("tested human validation needs validated_at" in error for error in errors))
            validation["method"] = "clean_session_relearn"
            validation["validated_at"] = REAL_OLD_TIME
            errors, _ = ld.validate_state(learn_root, state_path, state)
            self.assertEqual(errors, [])


class MigrationTests(unittest.TestCase):
    def make_current_package(self, root: Path) -> Path:
        learn_root = root / ".learn"
        topic_root = learn_root / "topics" / "python"
        topic_root.mkdir(parents=True)
        state = {
            "schema_version": ld.SCHEMA_VERSION,
            "topic": "Python",
            "slug": "python",
            "category": "programming",
            "created_at": REAL_OLD_TIME,
            "updated_at": REAL_OLD_TIME,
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
        index = {
            "schema_version": ld.SCHEMA_VERSION,
            "active_topic": "python",
            "created_at": REAL_OLD_TIME,
            "updated_at": REAL_OLD_TIME,
            "topics": [
                {
                    "id": "python",
                    "name": "Python",
                    "category": "programming",
                    "status": "active",
                    "created_at": REAL_OLD_TIME,
                    "updated_at": REAL_OLD_TIME,
                    "last_accessed_at": REAL_OLD_TIME,
                    "relative_path": "topics/python",
                }
            ],
        }
        ld.write_json_atomic(learn_root / "index.json", index)
        return learn_root

    def test_061_state_migrates_without_inventing_note_content(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            learn_root = Path(raw) / ".learn"
            state_path = learn_root / "topics" / "python" / "state.json"
            state_path.parent.mkdir(parents=True)
            state = {
                "schema_version": "0.6.1-alpha",
                "topic": "Python",
                "slug": "python",
                "category": "programming",
                "created_at": REAL_OLD_TIME,
                "updated_at": REAL_OLD_TIME,
                "overview_path": None,
                "concepts": [],
                "unknown": "keep",
            }
            migrated, changed = ld.migrate_state(state, state_path, ld.real_now())
            self.assertTrue(changed)
            self.assertEqual(migrated["schema_version"], ld.SCHEMA_VERSION)
            self.assertEqual(migrated["unknown"], "keep")
            self.assertIsNone(migrated["overview_path"])
            self.assertFalse((state_path.parent / "notes").exists())

    def test_0642_state_migration_does_not_invent_learning_or_human_evidence(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            state_path = Path(raw) / ".learn" / "topics" / "python" / "state.json"
            state_path.parent.mkdir(parents=True)
            state = {
                "schema_version": "0.6.4.2-alpha",
                "topic": "Python",
                "slug": "python",
                "category": "programming",
                "created_at": REAL_OLD_TIME,
                "updated_at": REAL_OLD_TIME,
                "overview_path": None,
                "learning_path_path": None,
                "teaching_strategy": None,
                "concepts": [
                    {
                        "id": "types",
                        "learning_status": "working",
                        "confidence": "medium",
                        "important_errors": [],
                        "value_signals": {},
                        "source_grounding": {
                            "status": "unverified",
                            "source_ids": [],
                            "last_verified_at": None,
                        },
                        "tutorial_quality": {
                            "status": "complete",
                            "scope": "legacy scope",
                            "checked_at": REAL_OLD_TIME,
                            "missing": [],
                        },
                        "review_schedule": None,
                    }
                ],
            }
            migrated, changed = ld.migrate_state(state, state_path, ld.real_now())
            concept = migrated["concepts"][0]
            self.assertTrue(changed)
            self.assertEqual(migrated["schema_version"], ld.SCHEMA_VERSION)
            self.assertEqual(concept["learning_status"], "working")
            self.assertEqual(concept["confidence"], "medium")
            self.assertNotIn("learning_evidence", concept)
            self.assertNotIn("tutorial_issues", concept)
            self.assertEqual(concept["tutorial_quality"]["status"], "complete")
            self.assertNotIn("human_validation", concept["tutorial_quality"])

    def test_05_state_preserves_errors_unknown_fields_and_value_signals(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            state_path = Path(raw) / ".learn" / "topics" / "python" / "state.json"
            state_path.parent.mkdir(parents=True)
            state = {
                "schema_version": "0.5-alpha",
                "topic": "Python",
                "slug": "python",
                "created_at": REAL_OLD_TIME,
                "updated_at": REAL_OLD_TIME,
                "target": {"project_context": "legacy project"},
                "concepts": [
                    {
                        "id": "closure",
                        "priority": "high",
                        "exposure": "seen",
                        "learning_status": "working",
                        "selected_depth": "interview",
                        "project_value": "high",
                        "important_errors": [
                            {"error": "old-a"},
                            {"error": "old-b"},
                        ],
                        "unknown_concept": "keep",
                    }
                ],
                "unknown_top": {"keep": True},
            }
            migrated, changed = ld.migrate_state(state, state_path, ld.real_now())
            concept = migrated["concepts"][0]
            self.assertTrue(changed)
            self.assertEqual(migrated["schema_version"], ld.SCHEMA_VERSION)
            self.assertEqual(migrated["category"], "other")
            self.assertEqual(migrated["target"]["context"], "legacy project")
            self.assertEqual(migrated["unknown_top"], {"keep": True})
            self.assertEqual(concept["unknown_concept"], "keep")
            self.assertEqual(
                concept["important_errors"],
                [{"error": "old-a"}, {"error": "old-b"}],
            )
            self.assertEqual(concept["value_signals"]["project"], "high")
            self.assertEqual(concept["review_schedule"]["interval_days"], 1)
            self.assertEqual(
                concept["source_grounding"],
                {
                    "status": "unverified",
                    "source_ids": [],
                    "last_verified_at": None,
                },
            )

    def test_06_state_registers_existing_overview_without_rewriting_it(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            state_path = Path(raw) / ".learn" / "topics" / "python" / "state.json"
            state_path.parent.mkdir(parents=True)
            overview = state_path.parent / "OVERVIEW.md"
            overview.write_text("# Python\n\n## Custom\n\nkeep\n", encoding="utf-8")
            before = ld.file_revision(overview)
            state = {
                "schema_version": "0.6-alpha",
                "topic": "Python",
                "slug": "python",
                "category": "programming",
                "created_at": REAL_OLD_TIME,
                "updated_at": REAL_OLD_TIME,
                "concepts": [],
                "unknown": "keep",
            }
            migrated, changed = ld.migrate_state(state, state_path, ld.real_now())
            self.assertTrue(changed)
            self.assertEqual(migrated["overview_path"], "topics/python/OVERVIEW.md")
            self.assertEqual(migrated["unknown"], "keep")
            self.assertEqual(ld.file_revision(overview), before)

    def test_legacy_topic_journal_is_backed_up_and_moved_idempotently(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            learn_root = self.make_current_package(Path(raw))
            legacy = learn_root / "topics" / "python" / "STUDY-LOG.md"
            legacy.write_text("legacy body\n", encoding="utf-8")
            args = argparse.Namespace(
                learn_root=str(learn_root), start=None, max_parent_levels=8
            )
            with redirect_stdout(io.StringIO()):
                self.assertEqual(ld.command_migrate(args), 0)
            moved = learn_root / "journals" / "legacy" / "python" / "STUDY-LOG.md"
            self.assertFalse(legacy.exists())
            self.assertEqual(moved.read_text(encoding="utf-8"), "legacy body\n")
            backups = list((learn_root / "backups").glob("migration-to-0.6.4.4.1-*"))
            self.assertEqual(len(backups), 1)
            self.assertTrue((backups[0] / "topics" / "python" / "STUDY-LOG.md").is_file())

            output = io.StringIO()
            with redirect_stdout(output):
                self.assertEqual(ld.command_migrate(args), 0)
            self.assertFalse(json.loads(output.getvalue())["changed"])
            self.assertEqual(len(list((learn_root / "backups").glob("migration-to-0.6.4.4.1-*"))), 1)

    def test_full_migration_is_valid_and_idempotent_for_all_supported_versions(self) -> None:
        for version in (
            "0.5-alpha",
            "0.6-alpha",
            "0.6.1-alpha",
            "0.6.2-alpha",
            "0.6.4-alpha",
            "0.6.4.1-alpha",
            "0.6.4.2-alpha",
        ):
            with self.subTest(version=version), tempfile.TemporaryDirectory() as raw:
                learn_root = Path(raw) / ".learn"
                state_path = learn_root / "topics" / "python" / "state.json"
                state_path.parent.mkdir(parents=True)
                state = {
                    "schema_version": version,
                    "topic": "Python",
                    "slug": "python",
                    "created_at": REAL_OLD_TIME,
                    "updated_at": REAL_OLD_TIME,
                    "concepts": [],
                }
                if version != "0.5-alpha":
                    state["category"] = "programming"
                if version in {"0.6.1-alpha", "0.6.2-alpha"}:
                    state["overview_path"] = None
                ld.write_json_atomic(state_path, state)
                args = argparse.Namespace(
                    learn_root=str(learn_root), start=None, max_parent_levels=8
                )
                with redirect_stdout(io.StringIO()):
                    self.assertEqual(ld.command_migrate(args), 0)
                migrated = ld.load_json(state_path)
                self.assertEqual(migrated["schema_version"], ld.SCHEMA_VERSION)
                self.assertIsNone(migrated["learning_path_path"])
                self.assertIsNone(migrated["teaching_strategy"])
                registry = ld.load_json(
                    learn_root / "topics" / "python" / "sources" / "registry.json"
                )
                self.assertEqual(registry["schema_version"], ld.SCHEMA_VERSION)
                self.assertEqual(registry["topic_id"], "python")
                self.assertEqual(registry["sources"], [])
                errors, _ = ld.validate_all(learn_root)
                self.assertEqual(errors, [])

                output = io.StringIO()
                with redirect_stdout(output):
                    self.assertEqual(ld.command_migrate(args), 0)
                self.assertFalse(json.loads(output.getvalue())["changed"])

    def test_062_migration_keeps_note_bytes_and_marks_lazy_grounding(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            learn_root = Path(raw) / ".learn"
            topic_root = learn_root / "topics" / "python"
            note_path = topic_root / "notes" / "closure.md"
            note_path.parent.mkdir(parents=True)
            note_body = "# Closure\n\n## 用户章节\n\n这段原文必须保持逐字不变。\n"
            note_path.write_text(note_body, encoding="utf-8")
            note_revision = ld.file_revision(note_path)
            state_path = topic_root / "state.json"
            ld.write_json_atomic(
                state_path,
                {
                    "schema_version": "0.6.2-alpha",
                    "topic": "Python",
                    "slug": "python",
                    "category": "programming",
                    "created_at": REAL_OLD_TIME,
                    "updated_at": REAL_OLD_TIME,
                    "overview_path": None,
                    "survey": {
                        "source_verification": {
                            "status": "done",
                            "checked_at": "2026-08-20",
                            "sources": [
                                {
                                    "title": "Legacy inline reference",
                                    "url": "https://example.com/legacy",
                                }
                            ],
                        }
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
                            "review_schedule": None,
                        }
                    ],
                },
            )
            args = argparse.Namespace(
                learn_root=str(learn_root), start=None, max_parent_levels=8
            )

            with redirect_stdout(io.StringIO()):
                self.assertEqual(ld.command_migrate(args), 0)

            migrated = ld.load_json(state_path)
            concept = migrated["concepts"][0]
            verification = migrated["survey"]["source_verification"]
            registry = ld.load_json(topic_root / "sources" / "registry.json")
            self.assertEqual(concept["source_grounding"]["status"], "unverified")
            self.assertEqual(concept["source_grounding"]["source_ids"], [])
            self.assertEqual(verification["source_ids"], [])
            self.assertEqual(verification["freshness"], "not_verified")
            self.assertEqual(registry["sources"], [])
            self.assertEqual(ld.file_revision(note_path), note_revision)
            self.assertEqual(note_path.read_text(encoding="utf-8"), note_body)

    def test_063_migration_is_lazy_and_preserves_source_artifacts(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            learn_root = self.make_current_package(Path(raw))
            topic_root = learn_root / "topics" / "python"
            state_path = topic_root / "state.json"
            state = ld.load_json(state_path)
            state["schema_version"] = "0.6.3-alpha"
            state.pop("learning_path_path")
            state.pop("teaching_strategy")
            ld.write_json_atomic(state_path, state)

            registry = {
                "schema_version": "0.6.3-alpha",
                "topic_id": "python",
                "created_at": REAL_OLD_TIME,
                "updated_at": REAL_OLD_TIME,
                "sources": [],
                "unknown_registry": "keep",
            }
            source_index = {
                "schema_version": "0.6.3-alpha",
                "index_version": 1,
                "topic_id": "python",
                "created_at": REAL_OLD_TIME,
                "updated_at": REAL_OLD_TIME,
                "sources": [],
                "unknown_index": "keep",
            }
            ld.write_json_atomic(topic_root / "sources" / "registry.json", registry)
            ld.write_json_atomic(topic_root / "sources" / "index.json", source_index)
            index = ld.load_json(learn_root / "index.json")
            index["schema_version"] = "0.6.3-alpha"
            ld.write_json_atomic(learn_root / "index.json", index)

            args = argparse.Namespace(
                learn_root=str(learn_root), start=None, max_parent_levels=8
            )
            with redirect_stdout(io.StringIO()):
                self.assertEqual(ld.command_migrate(args), 0)

            migrated = ld.load_json(state_path)
            migrated_registry = ld.load_json(
                topic_root / "sources" / "registry.json"
            )
            migrated_source_index = ld.load_json(
                topic_root / "sources" / "index.json"
            )
            self.assertEqual(migrated["schema_version"], ld.SCHEMA_VERSION)
            self.assertIsNone(migrated["learning_path_path"])
            self.assertIsNone(migrated["teaching_strategy"])
            self.assertFalse((topic_root / "LEARNING_PATH.md").exists())
            self.assertEqual(migrated_registry["schema_version"], ld.SCHEMA_VERSION)
            self.assertEqual(migrated_registry["unknown_registry"], "keep")
            self.assertEqual(migrated_source_index["schema_version"], ld.SCHEMA_VERSION)
            self.assertEqual(migrated_source_index["unknown_index"], "keep")
            self.assertEqual(ld.validate_all(learn_root)[0], [])

            output = io.StringIO()
            with redirect_stdout(output):
                self.assertEqual(ld.command_migrate(args), 0)
            self.assertFalse(json.loads(output.getvalue())["changed"])

    def test_064_migration_keeps_tutorial_bytes_and_does_not_fake_readability(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            learn_root = self.make_current_package(Path(raw))
            topic_root = learn_root / "topics" / "python"
            note_path = topic_root / "notes" / "sorting.md"
            note_path.parent.mkdir(parents=True, exist_ok=True)
            note_body = (
                "# Sorting\n\n# Part A — 快速复习\n\n旧的高密度摘要。\n\n"
                "# Part B — 详细学习\n\n```python\nprint('完整长示例仍保持原字节')\n```\n\n"
                "## 用户章节\n\n不得在 migration 中重排。\n"
            )
            note_path.write_text(note_body, encoding="utf-8")
            before = ld.file_revision(note_path)

            state_path = topic_root / "state.json"
            state = ld.load_json(state_path)
            state["schema_version"] = "0.6.4-alpha"
            state["concepts"] = [
                {
                    "id": "sorting",
                    "important_errors": [],
                    "value_signals": {},
                    "note_path": "topics/python/notes/sorting.md",
                    "review_schedule": None,
                    "source_grounding": {
                        "status": "unverified",
                        "source_ids": [],
                        "last_verified_at": None,
                    },
                }
            ]
            ld.write_json_atomic(state_path, state)
            index_path = learn_root / "index.json"
            index = ld.load_json(index_path)
            index["schema_version"] = "0.6.4-alpha"
            ld.write_json_atomic(index_path, index)

            args = argparse.Namespace(
                learn_root=str(learn_root), start=None, max_parent_levels=8
            )
            with redirect_stdout(io.StringIO()):
                self.assertEqual(ld.command_migrate(args), 0)

            migrated = ld.load_json(state_path)
            self.assertEqual(migrated["schema_version"], ld.SCHEMA_VERSION)
            self.assertNotIn("tutorial_quality", migrated["concepts"][0])
            self.assertEqual(ld.file_revision(note_path), before)
            self.assertEqual(note_path.read_text(encoding="utf-8"), note_body)

    def test_validation_rejects_cross_registry_grounding_reference(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            learn_root = self.make_current_package(Path(raw))
            args = argparse.Namespace(
                learn_root=str(learn_root), start=None, max_parent_levels=8
            )
            with redirect_stdout(io.StringIO()):
                self.assertEqual(ld.command_migrate(args), 0)
            state_path = learn_root / "topics" / "python" / "state.json"
            state = ld.load_json(state_path)
            state["concepts"] = [
                {
                    "id": "closure",
                    "important_errors": [],
                    "value_signals": {},
                    "note_path": None,
                    "review_schedule": None,
                    "source_grounding": {
                        "status": "verified",
                        "source_ids": ["S999"],
                        "last_verified_at": REAL_OLD_TIME,
                    },
                }
            ]
            ld.write_json_atomic(state_path, state)

            errors, _ = ld.validate_all(learn_root)
            self.assertTrue(any("missing current Topic Sources ['S999']" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
