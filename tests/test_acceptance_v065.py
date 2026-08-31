from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
SCRIPT_DIR = ROOT / "shared" / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))

import git_learning as gl  # noqa: E402
import learning_data as ld  # noqa: E402
import source_data as sd  # noqa: E402
from tests.test_learning_repository import add_topic, git, initialize  # noqa: E402


class V065AcceptanceTests(unittest.TestCase):
    def test_protocol_covers_a_through_ai_and_keeps_human_gates_not_run(self) -> None:
        protocol = (ROOT / "TEST_PROTOCOL_V0.6.5.md").read_text(encoding="utf-8")
        ids = [chr(code) for code in range(ord("A"), ord("Z") + 1)] + [
            "AA", "AB", "AC", "AD", "AE", "AF", "AG", "AH", "AI"
        ]
        for test_id in ids:
            self.assertIn(f"| {test_id} |", protocol)
        for gate in (
            "Personal Repo Daily Use",
            "Git History Readability",
            "Recovery Usability",
            "Cross-project Resume",
            "Cross-device Simulation",
            "Raw Material Safety",
        ):
            self.assertIn(f"{gate}: NOT RUN", protocol)
            self.assertNotIn(f"{gate}: PASS", protocol)

    def test_f_g_h_one_meaningful_commit_per_completed_operation(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw) / "personal-learning"
            learn_root, _ = initialize(root)
            candidates = add_topic(learn_root, "java")
            note = learn_root / "topics" / "java" / "notes" / "threads.md"
            note.parent.mkdir(parents=True)
            note.write_text("lesson\n", encoding="utf-8")
            candidates.append(note)
            start_count = int(git(root, "rev-list", "--count", "HEAD"))
            explain = gl.snapshot_operation(
                learn_root,
                operation_type="explain",
                topic="java",
                outcome="understand thread pool rejection flow",
                candidates=candidates,
            )
            note.write_text("lesson + practice\n", encoding="utf-8")
            practice = gl.snapshot_operation(
                learn_root,
                operation_type="practice",
                topic="java",
                outcome="complete rejection exercise",
                candidates=[note],
            )
            note.write_text("lesson + practice + review\n", encoding="utf-8")
            review = gl.snapshot_operation(
                learn_root,
                operation_type="review",
                topic="java",
                outcome="record reliability gaps",
                candidates=[note],
            )
            self.assertEqual([explain["status"], practice["status"], review["status"]], ["committed"] * 3)
            self.assertEqual(int(git(root, "rev-list", "--count", "HEAD")), start_count + 3)
            subjects = git(root, "log", "-3", "--pretty=%s").splitlines()
            self.assertTrue(subjects[0].startswith("review(java):"))
            self.assertTrue(subjects[1].startswith("practice(java):"))
            self.assertTrue(subjects[2].startswith("learn(java):"))

    def test_i_j_k_ac_timestamp_validation_git_and_mastery_boundaries(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw) / "personal-learning"
            learn_root, _ = initialize(root)
            candidates = add_topic(learn_root)
            gl.snapshot_operation(
                learn_root,
                operation_type="topic",
                topic="python",
                outcome="initialize Python path",
                candidates=candidates,
            )
            state_path = learn_root / "topics" / "python" / "state.json"
            state_before = state_path.read_bytes()
            state = ld.load_json(state_path)
            state["updated_at"] = "2026-08-31T23:59:59+08:00"
            ld.write_json_atomic(state_path, state)
            timestamp = gl.snapshot_operation(
                learn_root,
                operation_type="explain",
                topic="python",
                outcome="master timestamps",
                candidates=[state_path],
            )
            self.assertEqual(timestamp["status"], "no_meaningful_change")
            self.assertNotEqual(state_path.read_bytes(), state_before)

            index_path = learn_root / "index.json"
            index = ld.load_json(index_path)
            index["schema_version"] = "future"
            ld.write_json_atomic(index_path, index)
            blocked = gl.snapshot_operation(
                learn_root,
                operation_type="explain",
                topic="python",
                outcome="study invalid data",
                candidates=[index_path],
            )
            self.assertEqual(blocked["status"], "blocked")
            with mock.patch.object(gl, "git_version", side_effect=gl.GitLearningError("missing")):
                unavailable = gl.snapshot_operation(
                    learn_root,
                    operation_type="explain",
                    topic="python",
                    outcome="study safely",
                    candidates=[state_path],
                )
            self.assertEqual(unavailable["learning"], "success")
            self.assertEqual(unavailable["status"], "unavailable")

    def test_l_m_n_o_p_q_r_s_t_candidate_and_safety_contracts(self) -> None:
        source = Path(gl.__file__).read_text(encoding="utf-8")
        snapshot_source = source[source.index("def snapshot_operation("):source.index("def repository_status(")]
        self.assertNotIn('["add", "."]', snapshot_source)
        self.assertIn("safety_scan(included)", snapshot_source)
        self.assertIn("source_policy_map", source)
        self.assertEqual(ld.SOURCE_SYNC_POLICIES, {"tracked", "metadata_only", "local_only"})
        managed = gl.MANAGED_GITIGNORE
        for expected in (".learn/backups/", "sources/index.json", "sources/materials/", ".env"):
            self.assertIn(expected, managed)
        self.assertIn("Registry", (ROOT / "shared" / "PERSONAL_REPOSITORY.md").read_text(encoding="utf-8"))

    def test_u_v_w_x_remote_operations_are_explicit_and_nondestructive(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw) / "personal-learning"
            learn_root, _ = initialize(root)
            push = gl.manual_push(learn_root)
            self.assertEqual(push["status"], "blocked")
            self.assertIn("local only", push["reason"])
            (root / "dirty.txt").write_text("dirty", encoding="utf-8")
            pull = gl.manual_pull(learn_root)
            self.assertEqual(pull["status"], "blocked")
            source = Path(gl.__file__).read_text(encoding="utf-8")
            self.assertIn('"pull", "--ff-only"', source)
            for forbidden in ("reset --hard", "push --force", "rebase --onto"):
                self.assertNotIn(forbidden, source)

    def test_aa_ab_ad_ai_clone_resumes_without_machine_path_or_raw_material(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            repository = root / "personal-learning"
            learn_root, _ = initialize(repository)
            candidates = add_topic(learn_root, "network")
            note = learn_root / "topics" / "network" / "notes" / "tcp.md"
            note.parent.mkdir(parents=True)
            note.write_text("portable TCP model\n", encoding="utf-8")
            material = learn_root / "topics" / "network" / "sources" / "materials" / "course.pdf"
            material.parent.mkdir(parents=True)
            material.write_bytes(b"%PDF fixture")
            sd.register_source(
                learn_root,
                "network",
                title="Course PDF",
                source_type="pdf",
                authority="user_provided",
                relative_path=material.relative_to(learn_root).as_posix(),
            )
            candidates.extend([note, material, learn_root / "topics/network/sources/registry.json"])
            gl.snapshot_operation(
                learn_root,
                operation_type="topic",
                topic="network",
                outcome="initialize TCP learning path",
                candidates=candidates,
            )
            clone = root / "second-machine"
            subprocess.run(["git", "clone", str(repository), str(clone)], capture_output=True, check=True)
            cloned_learn = clone / ".learn"
            self.assertTrue((cloned_learn / "topics/network/notes/tcp.md").is_file())
            self.assertFalse((cloned_learn / "topics/network/sources/materials/course.pdf").exists())
            errors, _ = gl.validate_learning_repository(cloned_learn)
            self.assertEqual(errors, [])
            machine_config = root / "second-machine-config.json"
            gl.write_machine_config(cloned_learn, machine_config)
            unrelated = root / "unrelated-project"
            unrelated.mkdir()
            with mock.patch.dict(
                os.environ,
                {"LEARN_HOME": "", "LEARN_CONFIG_PATH": str(machine_config)},
            ):
                discovered, method = ld.discover_learn_root(None, str(unrelated), 0)
            self.assertEqual(discovered, cloned_learn.resolve())
            self.assertEqual(method, "machine-config")
            tracked = git(clone, "ls-files").lower()
            for forbidden in ("transcript", "conversation-id", "prompt-archive"):
                self.assertNotIn(forbidden, tracked)
            old_path_search = subprocess.run(
                ["git", "grep", "-I", "-n", "-F", str(learn_root.resolve())],
                cwd=str(clone),
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertNotEqual(old_path_search.returncode, 0)

    def test_ae_af_ah_git_unavailable_toggle_and_nested_guard_contracts(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            personal = root / "personal"
            learn_root, _ = initialize(personal)
            gl.configure_auto_commit(learn_root, False)
            disabled = gl.snapshot_operation(
                learn_root,
                operation_type="explain",
                topic="python",
                outcome="study without Git snapshot",
                candidates=[learn_root / "index.json"],
            )
            self.assertEqual(disabled["status"], "disabled")
            with mock.patch.object(gl, "git_version", side_effect=gl.GitLearningError("git missing")):
                unavailable = gl.snapshot_operation(
                    learn_root,
                    operation_type="explain",
                    topic="python",
                    outcome="study while Git is unavailable",
                    candidates=[learn_root / "index.json"],
                    force_auto=True,
                )
            self.assertEqual(unavailable["status"], "unavailable")
            self.assertEqual(unavailable["learning"], "success")

            project = root / "project"
            project.mkdir()
            git(project, "init")
            with self.assertRaises(gl.GitLearningError):
                gl.initialize_personal_repository(
                    project / "nested-home", config_path=project / "config.json"
                )
            self.assertFalse((project / "nested-home" / ".git").exists())


if __name__ == "__main__":
    unittest.main()
