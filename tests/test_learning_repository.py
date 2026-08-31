from __future__ import annotations

import argparse
import io
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock


SCRIPT_DIR = Path(__file__).resolve().parents[1] / "shared" / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))

import git_learning as gl  # noqa: E402
import learning_data as ld  # noqa: E402
import source_data as sd  # noqa: E402


def git(root: Path, *args: str) -> str:
    completed = subprocess.run(
        ["git", *args],
        cwd=str(root),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if completed.returncode != 0:
        raise AssertionError(completed.stderr or completed.stdout)
    return completed.stdout.strip()


def initialize(root: Path) -> tuple[Path, dict[str, object]]:
    root.mkdir()
    git(root, "init")
    git(root, "config", "user.name", "Test Learner")
    git(root, "config", "user.email", "learner@example.test")
    result = gl.initialize_personal_repository(
        root, config_path=root / "machine-config.json"
    )
    return root / ".learn", result


def add_topic(learn_root: Path, topic: str = "python") -> list[Path]:
    now = ld.iso_now()
    topic_root = learn_root / "topics" / topic
    topic_root.mkdir(parents=True)
    state = {
        "schema_version": ld.SCHEMA_VERSION,
        "topic": topic.title(),
        "slug": topic,
        "category": "programming",
        "created_at": now,
        "updated_at": now,
        "overview_path": None,
        "learning_path_path": None,
        "concepts": [],
        "deferred_topics": [],
        "completed_deep_dives": [],
        "weak_areas": [],
        "practice_records": [],
        "review_records": [],
        "pending_review": None,
        "teaching_strategy": None,
        "next_action": None,
    }
    state_path = topic_root / "state.json"
    registry_path = topic_root / "sources" / "registry.json"
    ld.write_json_atomic(state_path, state)
    ld.write_json_atomic(registry_path, sd.empty_registry(topic))
    states = ld.load_states(learn_root)
    existing = ld.load_json(learn_root / "index.json")
    candidate = ld.build_index(existing, states, ld.real_now(), activate=topic)
    candidate, _ = ld.finalize_index_timestamp(existing, candidate, ld.real_now())
    ld.write_json_atomic(learn_root / "index.json", candidate)
    return [state_path, registry_path, learn_root / "index.json"]


class PersonalRepositoryInitializationTests(unittest.TestCase):
    def test_independent_home_initializes_and_reuses_existing_repo(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw) / "personal-learning"
            learn_root, result = initialize(root)
            self.assertEqual(result["git_initialized"], False)
            self.assertEqual(result["snapshot"]["status"], "committed")  # type: ignore[index]
            self.assertEqual(gl.find_git_root(learn_root), root.resolve())
            self.assertTrue((learn_root / "index.json").is_file())
            self.assertTrue((learn_root / "repository.json").is_file())
            self.assertIn(gl.MANAGED_BEGIN, (root / ".gitignore").read_text(encoding="utf-8"))
            machine = json.loads((root / "machine-config.json").read_text(encoding="utf-8"))
            self.assertEqual(Path(machine["learn_home"]), learn_root.resolve())
            self.assertEqual(git(root, "remote"), "")

    def test_managed_gitignore_preserves_user_rules(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw) / "personal-learning"
            root.mkdir()
            (root / ".gitignore").write_text("custom-user-rule\n", encoding="utf-8")
            git(root, "init")
            git(root, "config", "user.name", "Test Learner")
            git(root, "config", "user.email", "learner@example.test")
            initialize_result = gl.initialize_personal_repository(
                root, config_path=root / "machine-config.json"
            )
            self.assertTrue(initialize_result["initialized"])
            text = (root / ".gitignore").read_text(encoding="utf-8")
            self.assertIn("custom-user-rule", text)
            self.assertEqual(text.count(gl.MANAGED_BEGIN), 1)
            self.assertEqual(text.count(gl.MANAGED_END), 1)

    def test_nested_repo_guard_does_not_create_nested_git(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            project = Path(raw) / "project"
            project.mkdir()
            git(project, "init")
            nested = project / "personal-learning"
            with self.assertRaises(gl.GitLearningError):
                gl.initialize_personal_repository(
                    nested, config_path=project / "machine-config.json"
                )
            self.assertFalse((nested / ".git").exists())

    def test_explicit_legacy_import_preserves_source_and_creates_one_initial_snapshot(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            source = root / "old-project" / ".learn"
            topic_root = source / "topics" / "python"
            topic_root.mkdir(parents=True)
            old_time = "2026-08-20T10:00:00+08:00"
            ld.write_json_atomic(
                topic_root / "state.json",
                {
                    "schema_version": "0.6.4.4.1-alpha",
                    "topic": "Python",
                    "slug": "python",
                    "category": "programming",
                    "created_at": old_time,
                    "updated_at": old_time,
                    "overview_path": None,
                    "learning_path_path": None,
                    "concepts": [],
                    "deferred_topics": [],
                    "completed_deep_dives": [],
                    "weak_areas": [],
                    "practice_records": [],
                    "review_records": [],
                    "pending_review": None,
                    "teaching_strategy": None,
                    "next_action": None,
                },
            )
            old_registry = sd.empty_registry("python")
            old_registry["schema_version"] = "0.6.4.4.1-alpha"
            ld.write_json_atomic(topic_root / "sources" / "registry.json", old_registry)
            ld.write_json_atomic(
                source / "index.json",
                {
                    "schema_version": "0.6.4.4.1-alpha",
                    "active_topic": "python",
                    "created_at": old_time,
                    "updated_at": old_time,
                    "topics": [
                        {
                            "id": "python",
                            "name": "Python",
                            "category": "programming",
                            "status": "active",
                            "created_at": old_time,
                            "updated_at": old_time,
                            "last_accessed_at": old_time,
                            "relative_path": "topics/python",
                        }
                    ],
                },
            )
            destination = root / "personal-learning"
            destination.mkdir()
            git(destination, "init")
            git(destination, "config", "user.name", "Test Learner")
            git(destination, "config", "user.email", "learner@example.test")
            preview = gl.import_personal_home(
                source, destination, confirmed=False, config_path=root / "config.json"
            )
            self.assertEqual(preview["status"], "confirmation_required")
            self.assertFalse((destination / ".learn").exists())

            result = gl.import_personal_home(
                source, destination, confirmed=True, config_path=root / "config.json"
            )
            self.assertEqual(result["status"], "imported")
            self.assertTrue((source / "topics" / "python" / "state.json").is_file())
            self.assertTrue(Path(result["source_backup"]).is_dir())
            migrated = ld.load_json(destination / ".learn" / "topics" / "python" / "state.json")
            self.assertEqual(migrated["schema_version"], ld.SCHEMA_VERSION)
            self.assertEqual(git(destination, "rev-list", "--count", "HEAD"), "1")
            self.assertEqual(
                git(destination, "log", "-1", "--pretty=%s"),
                "init: import existing learning memory",
            )


class MeaningfulSnapshotTests(unittest.TestCase):
    def test_one_operation_commits_only_explicit_candidates(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw) / "personal-learning"
            learn_root, _ = initialize(root)
            candidates = add_topic(learn_root)
            unrelated = root / "unrelated.txt"
            unrelated.write_text("do not stage", encoding="utf-8")
            before = int(git(root, "rev-list", "--count", "HEAD"))
            result = gl.snapshot_operation(
                learn_root,
                operation_type="topic",
                topic="python",
                outcome="initialize Python learning path",
                candidates=candidates,
            )
            after = int(git(root, "rev-list", "--count", "HEAD"))
            self.assertEqual(result["status"], "committed")
            self.assertEqual(after, before + 1)
            self.assertNotIn("unrelated.txt", git(root, "show", "--name-only", "--format=", "HEAD"))
            self.assertIn("?? unrelated.txt", git(root, "status", "--short"))

    def test_timestamp_only_change_does_not_commit(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw) / "personal-learning"
            learn_root, _ = initialize(root)
            candidates = add_topic(learn_root)
            gl.snapshot_operation(
                learn_root,
                operation_type="topic",
                topic="python",
                outcome="initialize Python learning path",
                candidates=candidates,
            )
            state_path = learn_root / "topics" / "python" / "state.json"
            state = ld.load_json(state_path)
            state["updated_at"] = "2026-08-31T23:59:59+08:00"
            ld.write_json_atomic(state_path, state)
            before = git(root, "rev-parse", "HEAD")
            result = gl.snapshot_operation(
                learn_root,
                operation_type="explain",
                topic="python",
                outcome="study timestamps",
                candidates=[state_path],
            )
            self.assertEqual(result["status"], "no_meaningful_change")
            self.assertEqual(git(root, "rev-parse", "HEAD"), before)

    def test_validation_failure_and_disabled_mode_do_not_commit(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw) / "personal-learning"
            learn_root, _ = initialize(root)
            index = ld.load_json(learn_root / "index.json")
            index["schema_version"] = "future"
            ld.write_json_atomic(learn_root / "index.json", index)
            before = git(root, "rev-parse", "HEAD")
            blocked = gl.snapshot_operation(
                learn_root,
                operation_type="explain",
                topic="python",
                outcome="study invalid state",
                candidates=[learn_root / "index.json"],
            )
            self.assertEqual(blocked["status"], "blocked")
            self.assertEqual(git(root, "rev-parse", "HEAD"), before)

            index["schema_version"] = ld.SCHEMA_VERSION
            ld.write_json_atomic(learn_root / "index.json", index)
            gl.configure_auto_commit(learn_root, False)
            disabled = gl.snapshot_operation(
                learn_root,
                operation_type="explain",
                topic="python",
                outcome="study without snapshot",
                candidates=[learn_root / "index.json"],
            )
            self.assertEqual(disabled["status"], "disabled")

    def test_git_failure_is_nonfatal_to_learning(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw) / "personal-learning"
            learn_root, _ = initialize(root)
            with mock.patch.object(gl, "git_version", side_effect=gl.GitLearningError("git missing")):
                result = gl.snapshot_operation(
                    learn_root,
                    operation_type="explain",
                    topic="python",
                    outcome="study safely",
                    candidates=[learn_root / "index.json"],
                )
            self.assertEqual(result["learning"], "success")
            self.assertEqual(result["status"], "unavailable")


class CandidateSafetyTests(unittest.TestCase):
    def test_secret_filename_and_content_block_without_leaking_value(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw) / "personal-learning"
            learn_root, _ = initialize(root)
            env_file = learn_root / ".env"
            env_file.write_text("SAFE_TEST=value", encoding="utf-8")
            filename_result = gl.snapshot_operation(
                learn_root,
                operation_type="explain",
                topic="python",
                outcome="study config",
                candidates=[env_file],
            )
            self.assertEqual(filename_result["status"], "blocked")

            token_value = "ghp_abcdefghijklmnopqrstuvwxyz123456"
            note = learn_root / "topics" / "python" / "notes" / "secret.md"
            note.parent.mkdir(parents=True)
            note.write_text(f"test token: {token_value}\n", encoding="utf-8")
            content_result = gl.snapshot_operation(
                learn_root,
                operation_type="explain",
                topic="python",
                outcome="study token handling",
                candidates=[note],
            )
            serialized = json.dumps(content_result)
            self.assertEqual(content_result["status"], "blocked")
            self.assertNotIn(token_value, serialized)
            self.assertIn("...", serialized)

    def test_raw_material_is_excluded_but_registry_is_tracked(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw) / "personal-learning"
            learn_root, _ = initialize(root)
            base_candidates = add_topic(learn_root)
            gl.snapshot_operation(
                learn_root,
                operation_type="topic",
                topic="python",
                outcome="initialize Python learning path",
                candidates=base_candidates,
            )
            material = learn_root / "topics" / "python" / "sources" / "materials" / "sample.pdf"
            material.parent.mkdir(parents=True)
            material.write_bytes(b"%PDF-1.4 fake fixture")
            registered = sd.register_source(
                learn_root,
                "python",
                title="Sample PDF",
                source_type="pdf",
                authority="user_provided",
                relative_path=material.relative_to(learn_root).as_posix(),
            )
            registry = learn_root / "topics" / "python" / "sources" / "registry.json"
            result = gl.snapshot_operation(
                learn_root,
                operation_type="refresh",
                topic="python",
                outcome="record PDF source metadata",
                candidates=[material, registry],
            )
            self.assertEqual(registered["source"]["sync_policy"], "local_only")  # type: ignore[index]
            self.assertEqual(result["status"], "committed")
            tracked = git(root, "ls-files")
            self.assertIn(".learn/topics/python/sources/registry.json", tracked)
            self.assertNotIn("sample.pdf", tracked)

    def test_candidate_scan_scope_and_no_add_dot_are_contractual(self) -> None:
        source = Path(gl.__file__).read_text(encoding="utf-8")
        snapshot_source = source[source.index("def snapshot_operation("):source.index("def repository_status(")]
        self.assertNotIn('["add", "."]', snapshot_source)
        self.assertIn('run_git(["add", "-f", "--", *candidate_relative]', snapshot_source)
        self.assertIn("safety_scan(included)", snapshot_source)


class SyncAndRecoveryTests(unittest.TestCase):
    def test_markdown_conflict_helper_merges_disjoint_sections_only(self) -> None:
        base = "# Note\n\n## A\n\none\n\n## B\n\ntwo\n"
        ours = base.replace("one", "one-local")
        theirs = base.replace("two", "two-remote")
        merged = gl.merge_markdown_three_way(base, ours, theirs)
        self.assertIn("one-local", merged)
        self.assertIn("two-remote", merged)
        with self.assertRaises(ld.MergeConflict):
            gl.merge_markdown_three_way(
                base,
                base.replace("one", "local"),
                base.replace("one", "remote"),
            )

    def test_pull_dirty_guard_and_no_automatic_push(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw) / "personal-learning"
            learn_root, _ = initialize(root)
            (root / "manual.txt").write_text("dirty", encoding="utf-8")
            pull = gl.manual_pull(learn_root)
            self.assertEqual(pull["status"], "blocked")
            self.assertIn("Local learning changes", pull["reason"])
            self.assertEqual(git(root, "remote"), "")

    def test_file_recovery_requires_confirmation_and_creates_backup(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw) / "personal-learning"
            learn_root, _ = initialize(root)
            add_topic(learn_root)
            note = learn_root / "topics" / "python" / "notes" / "model.md"
            note.parent.mkdir(parents=True)
            note.write_text("Note v1\n", encoding="utf-8")
            gl.snapshot_operation(
                learn_root,
                operation_type="explain",
                topic="python",
                outcome="study model version one",
                candidates=[learn_root / "index.json", learn_root / "topics/python/state.json", learn_root / "topics/python/sources/registry.json", note],
            )
            v1 = git(root, "rev-parse", "HEAD")
            note.write_text("Note v2\n", encoding="utf-8")
            gl.snapshot_operation(
                learn_root,
                operation_type="explain",
                topic="python",
                outcome="study model version two",
                candidates=[note],
            )
            not_confirmed = gl.restore_file(
                learn_root, commit=v1, path="topics/python/notes/model.md", confirmed=False
            )
            self.assertEqual(not_confirmed["status"], "confirmation_required")
            self.assertEqual(note.read_text(encoding="utf-8"), "Note v2\n")
            restored = gl.restore_file(
                learn_root, commit=v1, path="topics/python/notes/model.md", confirmed=True
            )
            self.assertEqual(restored["status"], "restored")
            self.assertEqual(note.read_text(encoding="utf-8"), "Note v1\n")
            self.assertTrue(Path(restored["backup"]).is_file())
            self.assertEqual(Path(restored["backup"]).read_text(encoding="utf-8"), "Note v2\n")

    def test_topic_recovery_replaces_only_confirmed_topic_and_keeps_backup(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw) / "personal-learning"
            learn_root, _ = initialize(root)
            candidates = add_topic(learn_root)
            note = learn_root / "topics" / "python" / "notes" / "model.md"
            note.parent.mkdir(parents=True)
            note.write_text("Topic v1\n", encoding="utf-8")
            candidates.append(note)
            gl.snapshot_operation(
                learn_root,
                operation_type="topic",
                topic="python",
                outcome="initialize Python Topic",
                candidates=candidates,
            )
            v1 = git(root, "rev-parse", "HEAD")
            note.write_text("Topic v2\n", encoding="utf-8")
            extra = note.parent / "extra.md"
            extra.write_text("later file\n", encoding="utf-8")
            gl.snapshot_operation(
                learn_root,
                operation_type="explain",
                topic="python",
                outcome="add later Topic material",
                candidates=[note, extra],
            )
            preview = gl.restore_topic(
                learn_root, commit=v1, topic="python", confirmed=False
            )
            self.assertEqual(preview["status"], "confirmation_required")
            restored = gl.restore_topic(
                learn_root, commit=v1, topic="python", confirmed=True
            )
            self.assertEqual(restored["status"], "restored")
            self.assertEqual(note.read_text(encoding="utf-8"), "Topic v1\n")
            self.assertFalse(extra.exists())
            self.assertTrue((Path(restored["backup"]) / "notes" / "extra.md").is_file())

    def test_dangerous_automatic_resolution_commands_are_absent(self) -> None:
        source = Path(gl.__file__).read_text(encoding="utf-8")
        for command in ("reset --hard", "clean -fd", "push --force", "checkout .", "restore .", "rebase --onto"):
            self.assertNotIn(command, source)
        self.assertIn('"pull", "--ff-only"', source)


if __name__ == "__main__":
    unittest.main()
