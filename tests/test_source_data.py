from __future__ import annotations

import argparse
import copy
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path


SCRIPT_DIR = Path(__file__).resolve().parents[1] / "shared" / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))

import learning_data as ld  # noqa: E402
import source_data as sd  # noqa: E402


REAL_OLD_TIME = "2026-08-20T10:00:00+08:00"


def make_package(root: Path, *topic_ids: str) -> Path:
    learn_root = root / ".learn"
    for topic_id in topic_ids:
        topic_root = learn_root / "topics" / topic_id
        topic_root.mkdir(parents=True)
        ld.write_json_atomic(
            topic_root / "state.json",
            {
                "schema_version": sd.SOURCE_SCHEMA_VERSION,
                "topic": topic_id.title(),
                "slug": topic_id,
                "created_at": REAL_OLD_TIME,
                "updated_at": REAL_OLD_TIME,
            },
        )
    return learn_root


def add_local_source(
    learn_root: Path, topic_id: str, filename: str, content: str
) -> dict[str, object]:
    material = (
        learn_root
        / "topics"
        / topic_id
        / "sources"
        / "materials"
        / filename
    )
    material.parent.mkdir(parents=True, exist_ok=True)
    material.write_text(content, encoding="utf-8")
    return sd.register_source(
        learn_root,
        topic_id,
        title=filename,
        source_type="markdown",
        authority="user_provided",
        relative_path=material.relative_to(learn_root).as_posix(),
        status="current",
        checked=True,
    )


class SourceRegistryTests(unittest.TestCase):

    def test_sync_policy_defaults_are_conservative_and_overridable(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            learn_root = make_package(Path(raw), "python")
            url_source = sd.register_source(
                learn_root,
                "python",
                title="Official docs",
                source_type="official_docs",
                authority="official_docs",
                url="https://example.com/docs",
            )["source"]
            owned = learn_root / "topics" / "python" / "owned.md"
            owned.write_text("owned", encoding="utf-8")
            owned_source = sd.register_source(
                learn_root,
                "python",
                title="Owned note",
                source_type="markdown",
                authority="user_provided",
                relative_path=owned.relative_to(learn_root).as_posix(),
            )["source"]
            material = learn_root / "topics" / "python" / "sources" / "materials" / "book.md"
            material.parent.mkdir(parents=True)
            material.write_text("third party", encoding="utf-8")
            material_source = sd.register_source(
                learn_root,
                "python",
                title="Course material",
                source_type="markdown",
                authority="user_provided",
                relative_path=material.relative_to(learn_root).as_posix(),
            )["source"]
            explicitly_tracked = sd.register_source(
                learn_root,
                "python",
                title="Owned source",
                source_type="text",
                authority="user_provided",
                relative_path=material.relative_to(learn_root).as_posix(),
                sync_policy="tracked",
            )["source"]

            self.assertEqual(url_source["sync_policy"], "metadata_only")
            self.assertEqual(owned_source["sync_policy"], "tracked")
            self.assertEqual(material_source["sync_policy"], "local_only")
            self.assertEqual(explicitly_tracked["sync_policy"], "tracked")

    def test_tracked_url_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            learn_root = make_package(Path(raw), "python")
            with self.assertRaises(ld.LearnDataError):
                sd.register_source(
                    learn_root,
                    "python",
                    title="Remote only",
                    source_type="web",
                    authority="community",
                    url="https://example.com/remote",
                    sync_policy="tracked",
                )

    def test_video_teaching_metadata_round_trips_without_media_content(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            learn_root = make_package(Path(raw), "tls")
            result = sd.register_source(
                learn_root,
                "tls",
                title="TLS handshake animation",
                source_type="video",
                authority="authoritative",
                url="https://example.com/tls-animation",
                checked=True,
                roles=["teaching"],
                creator="Example creator",
                selected_scope="ClientHello through traffic keys",
                recommended_segment=None,
                reason="The animation makes message order visible",
            )
            source = result["source"]
            self.assertEqual(source["type"], "video")
            self.assertEqual(source["roles"], ["teaching"])
            self.assertEqual(source["creator"], "Example creator")
            self.assertEqual(
                source["selected_scope"], "ClientHello through traffic keys"
            )
            self.assertIsNone(source["recommended_segment"])
            self.assertNotIn("content", source)
            self.assertNotIn("transcript", source)


    def test_register_cli_checked_defaults_to_current(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            learn_root = make_package(Path(raw), "python")
            output = io.StringIO()
            with redirect_stdout(output):
                exit_code = sd.main(
                    [
                        "register",
                        "--learn-root",
                        str(learn_root),
                        "--topic",
                        "python",
                        "--title",
                        "Checked CLI source",
                        "--type",
                        "official_docs",
                        "--authority",
                        "official_docs",
                        "--url",
                        "https://example.com/cli-checked",
                        "--checked",
                    ]
                )

            self.assertEqual(exit_code, 0)
            result = json.loads(output.getvalue())
            self.assertEqual(result["source"]["status"], "current")
            self.assertEqual(result["source"]["roles"], ["evidence"])

    def test_checked_default_status_roles_and_repeat_registration(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            learn_root = make_package(Path(raw), "python")
            checked = sd.register_source(
                learn_root,
                "python",
                title="Checked",
                source_type="official_docs",
                authority="official_docs",
                url="https://example.com/checked",
                checked=True,
                roles=["evidence", "teaching", "evidence"],
            )
            unchecked = sd.register_source(
                learn_root,
                "python",
                title="Unchecked",
                source_type="technical_blog",
                authority="high_quality_blog",
                url="https://example.com/unchecked",
            )
            changed = sd.register_source(
                learn_root,
                "python",
                title="Changed",
                source_type="release_notes",
                authority="official_release",
                url="https://example.com/changed",
                status="changed",
                checked=True,
            )
            repeated = sd.register_source(
                learn_root,
                "python",
                title="Checked renamed",
                source_type="official_docs",
                authority="official_docs",
                url="https://example.com/checked#fragment",
                checked=True,
            )

            self.assertEqual(checked["source"]["status"], "current")  # type: ignore[index]
            self.assertEqual(checked["source"]["roles"], ["evidence", "teaching"])  # type: ignore[index]
            self.assertEqual(unchecked["source"]["status"], "unknown")  # type: ignore[index]
            self.assertEqual(unchecked["source"]["roles"], ["evidence"])  # type: ignore[index]
            self.assertEqual(changed["source"]["status"], "changed")  # type: ignore[index]
            self.assertEqual(
                checked["source"]["source_id"], repeated["source"]["source_id"]  # type: ignore[index]
            )

    def test_validation_requires_topic_registry(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            learn_root = make_package(Path(raw), "python")
            output = io.StringIO()
            args = argparse.Namespace(
                learn_root=str(learn_root),
                start=None,
                max_parent_levels=8,
                topic=None,
            )
            with redirect_stdout(output):
                self.assertEqual(sd.command_validate(args), 1)
            result = json.loads(output.getvalue())
            self.assertFalse(result["valid"])
            self.assertTrue(
                any("not initialized" in error for error in result["errors"])
            )

    def test_same_url_reuses_stable_source_id(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            learn_root = make_package(Path(raw), "langgraph")
            first = sd.register_source(
                learn_root,
                "langgraph",
                title="LangGraph Persistence",
                source_type="official_docs",
                authority="official_docs",
                url="HTTPS://Docs.LangChain.com:443/oss/python/langgraph/persistence/#top",
                status="current",
                checked=True,
                content_hash="a" * 64,
                tags=["persistence", "persistence"],
            )
            added_at = first["source"]["added_at"]
            checked_at = first["source"]["last_checked_at"]
            second = sd.register_source(
                learn_root,
                "langgraph",
                title="LangGraph Persistence",
                source_type="official_docs",
                authority="official_docs",
                url="https://docs.langchain.com/oss/python/langgraph/persistence",
                status="current",
                checked=False,
                tags=["persistence"],
            )

            registry, _ = sd.load_registry(learn_root, "langgraph")
            self.assertIsNotNone(registry)
            self.assertEqual(first["source"]["source_id"], "S001")
            self.assertEqual(second["source"]["source_id"], "S001")
            self.assertEqual(len(registry["sources"]), 1)  # type: ignore[index]
            self.assertEqual(registry["sources"][0]["tags"], ["persistence"])  # type: ignore[index]
            self.assertEqual(registry["sources"][0]["content_hash"], "a" * 64)  # type: ignore[index]
            self.assertEqual(registry["sources"][0]["added_at"], added_at)  # type: ignore[index]
            self.assertEqual(registry["sources"][0]["last_checked_at"], checked_at)  # type: ignore[index]
            self.assertEqual(
                registry["sources"][0]["url"],  # type: ignore[index]
                "https://docs.langchain.com/oss/python/langgraph/persistence",
            )
            self.assertEqual(sd.validate_registry(learn_root, "langgraph", registry)[0], [])

    def test_topics_have_isolated_registries(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            learn_root = make_package(Path(raw), "python", "java")
            python_source = sd.register_source(
                learn_root,
                "python",
                title="Python Docs",
                source_type="official_docs",
                authority="official_docs",
                url="https://docs.python.org/3/",
                status="current",
                checked=True,
            )
            java_source = sd.register_source(
                learn_root,
                "java",
                title="Java Docs",
                source_type="official_docs",
                authority="official_docs",
                url="https://docs.oracle.com/en/java/",
                status="current",
                checked=True,
            )

            python_registry, _ = sd.load_registry(learn_root, "python")
            java_registry, _ = sd.load_registry(learn_root, "java")
            self.assertEqual(python_source["source"]["source_id"], "S001")
            self.assertEqual(java_source["source"]["source_id"], "S001")
            self.assertEqual(python_registry["topic_id"], "python")  # type: ignore[index]
            self.assertEqual(java_registry["topic_id"], "java")  # type: ignore[index]
            self.assertNotEqual(
                python_registry["sources"][0]["url"],  # type: ignore[index]
                java_registry["sources"][0]["url"],  # type: ignore[index]
            )

    def test_local_source_must_stay_inside_learn_package(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            learn_root = make_package(root, "python")
            material = learn_root / "topics" / "python" / "sources" / "materials" / "guide.md"
            material.parent.mkdir(parents=True)
            material.write_text("grounded text", encoding="utf-8")

            result = sd.register_source(
                learn_root,
                "python",
                title="Local Guide",
                source_type="markdown",
                authority="user_provided",
                relative_path="topics\\python\\sources\\materials\\guide.md",
                status="current",
                checked=True,
            )
            self.assertEqual(
                result["source"]["relative_path"],
                "topics/python/sources/materials/guide.md",
            )
            with self.assertRaises(ld.LearnDataError):
                sd.register_source(
                    learn_root,
                    "python",
                    title="Outside",
                    source_type="text",
                    authority="user_provided",
                    relative_path=str(root / "outside.txt"),
                )

    def test_validation_rejects_duplicate_locator_and_bad_metadata(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            learn_root = make_package(Path(raw), "python")
            registry = sd.empty_registry("python")
            source = {
                "source_id": "S001",
                "title": "Python Docs",
                "type": "official_docs",
                "url": "https://docs.python.org/3/",
                "authority": "official_docs",
                "added_at": REAL_OLD_TIME,
                "last_checked_at": REAL_OLD_TIME,
                "content_hash": None,
                "revision": None,
                "status": "current",
                "tags": [],
            }
            registry["sources"] = [source, copy.deepcopy(source)]
            registry["sources"][1]["source_id"] = "S002"
            errors, _ = sd.validate_registry(learn_root, "python", registry)
            self.assertTrue(any("duplicate Source locator" in error for error in errors))

            registry["sources"] = [source]
            registry["sources"][0]["status"] = "0.927"
            errors, _ = sd.validate_registry(learn_root, "python", registry)
            self.assertTrue(any("invalid status" in error for error in errors))


class SourceIndexTests(unittest.TestCase):
    def test_incremental_refresh_rebuilds_only_changed_source(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            learn_root = make_package(Path(raw), "python")
            first = add_local_source(
                learn_root, "python", "closures.md", "A closure retains lexical state."
            )
            second = add_local_source(
                learn_root, "python", "decorators.md", "A decorator wraps a callable."
            )
            first_id = first["source"]["source_id"]  # type: ignore[index]
            second_id = second["source"]["source_id"]  # type: ignore[index]

            initial = sd.build_source_index(learn_root, "python")
            self.assertEqual(initial["rebuilt_source_ids"], [first_id, second_id])
            unchanged_index, _ = sd.load_index(learn_root, "python")
            unchanged_entry = copy.deepcopy(
                next(
                    entry
                    for entry in unchanged_index["sources"]  # type: ignore[index]
                    if entry["source_id"] == second_id
                )
            )

            unchanged = sd.build_source_index(learn_root, "python")
            self.assertFalse(unchanged["index_changed"])
            self.assertEqual(unchanged["skipped_source_ids"], [first_id, second_id])

            first_path = (
                learn_root
                / "topics"
                / "python"
                / "sources"
                / "materials"
                / "closures.md"
            )
            first_path.write_text(
                "A closure retains lexical state even after the outer call returns.",
                encoding="utf-8",
            )
            refreshed = sd.build_source_index(learn_root, "python")
            self.assertEqual(refreshed["rebuilt_source_ids"], [first_id])
            self.assertEqual(refreshed["skipped_source_ids"], [second_id])
            current_index, _ = sd.load_index(learn_root, "python")
            current_entry = next(
                entry
                for entry in current_index["sources"]  # type: ignore[index]
                if entry["source_id"] == second_id
            )
            self.assertEqual(current_entry, unchanged_entry)
            registry, _ = sd.load_registry(learn_root, "python")
            by_id = {source["source_id"]: source for source in registry["sources"]}  # type: ignore[index]
            self.assertEqual(by_id[first_id]["status"], "changed")
            self.assertEqual(by_id[second_id]["status"], "current")

    def test_search_is_topic_scoped_and_returns_chunk_identity(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            learn_root = make_package(Path(raw), "python", "java")
            source = add_local_source(
                learn_root,
                "python",
                "persistence.md",
                "A checkpointer persists graph state for a thread identifier.",
            )
            add_local_source(
                learn_root,
                "java",
                "threads.md",
                "A Java thread executes work concurrently.",
            )
            sd.build_source_index(learn_root, "python")
            sd.build_source_index(learn_root, "java")

            results = sd.search_source_index(
                learn_root, "python", "checkpointer thread identifier"
            )
            self.assertEqual(len(results), 1)
            self.assertEqual(results[0]["source_id"], source["source"]["source_id"])  # type: ignore[index]
            self.assertTrue(results[0]["chunk_id"].startswith("S001#C"))
            self.assertIn("checkpointer", results[0]["text"].lower())

    def test_missing_local_file_is_unavailable_and_cache_is_removed(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            learn_root = make_package(Path(raw), "python")
            source = add_local_source(
                learn_root, "python", "guide.md", "Durable evidence."
            )
            source_id = source["source"]["source_id"]  # type: ignore[index]
            sd.build_source_index(learn_root, "python")
            material = (
                learn_root
                / "topics"
                / "python"
                / "sources"
                / "materials"
                / "guide.md"
            )
            material.unlink()

            result = sd.build_source_index(learn_root, "python")
            self.assertEqual(result["unavailable_source_ids"], [source_id])
            index, _ = sd.load_index(learn_root, "python")
            self.assertEqual(index["sources"], [])  # type: ignore[index]
            registry, _ = sd.load_registry(learn_root, "python")
            self.assertEqual(registry["sources"][0]["status"], "unavailable")  # type: ignore[index]

    def test_deleted_index_rebuilds_without_changing_source_id(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            learn_root = make_package(Path(raw), "python")
            source = add_local_source(
                learn_root, "python", "guide.md", "Portable local evidence."
            )
            source_id = source["source"]["source_id"]  # type: ignore[index]
            sd.build_source_index(learn_root, "python")
            index_path = learn_root / sd.index_relative_path("python")
            index_path.unlink()

            rebuilt = sd.build_source_index(learn_root, "python")
            self.assertEqual(rebuilt["rebuilt_source_ids"], [source_id])
            registry, _ = sd.load_registry(learn_root, "python")
            self.assertEqual(registry["sources"][0]["source_id"], source_id)  # type: ignore[index]
            index, _ = sd.load_index(learn_root, "python")
            self.assertEqual(index["sources"][0]["source_id"], source_id)  # type: ignore[index]


class SourceVerificationTests(unittest.TestCase):
    def make_note(self, learn_root: Path, topic_id: str, name: str, body: str) -> str:
        note = learn_root / "topics" / topic_id / "notes" / name
        note.parent.mkdir(parents=True, exist_ok=True)
        note.write_text(body, encoding="utf-8")
        return note.relative_to(learn_root).as_posix()

    def test_valid_note_id_and_anchor_are_verified(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            learn_root = make_package(Path(raw), "langgraph")
            add_local_source(
                learn_root,
                "langgraph",
                "persistence.md",
                "A checkpointer persists graph state for each thread identifier.",
            )
            sd.build_source_index(learn_root, "langgraph")
            note = self.make_note(
                learn_root,
                "langgraph",
                "checkpointer.md",
                """# Checkpointer

# Part B — 详细学习

## 为什么存在

Checkpointer 保存图状态，使线程可以继续执行。

Sources: [S001]

## Sources

- [S001] Persistence Guide
  - authority: user_provided
  - evidence-anchor: `persists graph state for each thread identifier`
""",
            )

            result = sd.verify_note_sources(learn_root, "langgraph", note)
            self.assertTrue(result["valid"])
            self.assertEqual(result["verified_source_ids"], ["S001"])
            self.assertEqual(result["errors"], [])
            self.assertEqual(result["unresolved"], [])

    def test_unknown_source_id_fails_citation_integrity(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            learn_root = make_package(Path(raw), "python")
            add_local_source(
                learn_root, "python", "guide.md", "Canonical Python evidence."
            )
            sd.build_source_index(learn_root, "python")
            note = self.make_note(
                learn_root,
                "python",
                "closure.md",
                """# Closure

## Core

Claim. Sources: [S999]

## Sources

- [S999] Missing Source
""",
            )

            result = sd.verify_note_sources(learn_root, "python", note)
            self.assertFalse(result["valid"])
            self.assertTrue(
                any("not registered in current Topic" in error for error in result["errors"])
            )

    def test_body_citation_must_be_listed_in_sources_section(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            learn_root = make_package(Path(raw), "python")
            add_local_source(
                learn_root, "python", "guide.md", "Canonical Python evidence."
            )
            sd.build_source_index(learn_root, "python")
            note = self.make_note(
                learn_root,
                "python",
                "closure.md",
                """# Closure

## Core

Claim. Sources: [S001]

## Sources

This section forgot its structured Source entry.
""",
            )

            result = sd.verify_note_sources(learn_root, "python", note)
            self.assertFalse(result["valid"])
            self.assertTrue(
                any("missing from Sources section" in error for error in result["errors"])
            )

    def test_missing_anchor_and_changed_hash_are_unresolved(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            learn_root = make_package(Path(raw), "python")
            add_local_source(
                learn_root, "python", "guide.md", "Original current evidence."
            )
            sd.build_source_index(learn_root, "python")
            note = self.make_note(
                learn_root,
                "python",
                "closure.md",
                """# Closure

## Core

Claim. Sources: [S001]

## Sources

- [S001] Local Guide
  - evidence-anchor: `words that are not in the source`
""",
            )
            material = (
                learn_root
                / "topics"
                / "python"
                / "sources"
                / "materials"
                / "guide.md"
            )
            material.write_text("Changed current evidence.", encoding="utf-8")

            result = sd.verify_note_sources(learn_root, "python", note)
            self.assertFalse(result["valid"])
            self.assertEqual(result["verified_source_ids"], [])
            self.assertTrue(any("content hash changed" in item for item in result["unresolved"]))
            self.assertTrue(any("anchor was not found" in item for item in result["unresolved"]))


if __name__ == "__main__":
    unittest.main()
