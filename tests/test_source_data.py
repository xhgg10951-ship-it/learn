from __future__ import annotations

import copy
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT_DIR = Path(__file__).resolve().parents[1] / "shared" / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))

import learning_data as ld  # noqa: E402
import source_data as sd  # noqa: E402


REAL_OLD_TIME = "2026-08-20T10:00:00+08:00"


class SourceRegistryTests(unittest.TestCase):
    def make_package(self, root: Path, *topic_ids: str) -> Path:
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

    def test_same_url_reuses_stable_source_id(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            learn_root = self.make_package(Path(raw), "langgraph")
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
            learn_root = self.make_package(Path(raw), "python", "java")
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
            learn_root = self.make_package(root, "python")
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
            learn_root = self.make_package(Path(raw), "python")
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


if __name__ == "__main__":
    unittest.main()
