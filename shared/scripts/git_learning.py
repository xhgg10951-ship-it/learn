#!/usr/bin/env python3
"""Safe Git infrastructure for a V0.6.5-alpha Personal Learning Repository.

Learning operations own persistence and validation. This module only provides
machine-local home setup, explicit candidate snapshots, status/manual sync,
history, and confirmed file recovery. Git failure is always reported separately
from the already-completed learning operation.
"""

from __future__ import annotations

import argparse
import copy
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable
from contextlib import redirect_stdout

import learning_data as ld
import source_data as sd


GIT_TIMEOUT_SECONDS = 30
MAX_TRACKED_FILE_BYTES = 10 * 1024 * 1024
REPOSITORY_CONFIG = "repository.json"
MANAGED_BEGIN = "# BEGIN learn managed"
MANAGED_END = "# END learn managed"
MANAGED_GITIGNORE = """# BEGIN learn managed
# Transaction / migration rollback data stays local.
.learn/backups/

# Rebuildable indexes, runtime output, and caches.
.learn/**/sources/index.json
.learn/**/sources/materials/
.learn/**/runtime/
.learn/**/tmp/
.learn/**/temp/
.learn/**/logs/
**/__pycache__/
*.py[cod]
*.class
*.o
*.obj
*.log

# Local environments, editor state, and OS junk.
.env
.env.*
!.env.example
!.env.*.example
.idea/
.vscode/
*.swp
*~
.DS_Store
Thumbs.db
# END learn managed
"""

HIGH_RISK_EXACT_NAMES = {".env", "id_rsa", "id_ed25519"}
HIGH_RISK_NAME_PATTERNS = (
    re.compile(r"^\.env\..+", re.IGNORECASE),
    re.compile(r".+\.(?:pem|key)$", re.IGNORECASE),
    re.compile(r"^(?:credentials|secrets)(?:\..+)?$", re.IGNORECASE),
)
SECRET_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("private key header", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----")),
    ("GitHub-like token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})\b")),
    ("cloud access key", re.compile(r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b")),
    ("Bearer credential", re.compile(r"(?i)\bAuthorization\s*[:=]\s*Bearer\s+[A-Za-z0-9._~+/=-]{12,}")),
    (
        "credential assignment",
        re.compile(
            r"(?im)^\s*(?:password|passwd|secret|client_secret|api[_-]?key|access[_-]?token)\s*[:=]\s*['\"]?([^\s'\"#]{8,})"
        ),
    ),
    (
        "database credential URI",
        re.compile(r"(?i)\b(?:postgres(?:ql)?|mysql|mongodb(?:\+srv)?|redis)://[^\s/:]+:[^\s/@]+@"),
    ),
)
VOLATILE_JSON_KEYS = {
    "updated_at",
    "checked_at",
    "last_checked_at",
    "last_verified_at",
    "indexed_at",
    "content_hash",
    "revision",
}
OPERATION_TYPES = {
    "topic": "topic",
    "explain": "learn",
    "learn": "learn",
    "practice": "practice",
    "review": "review",
    "refresh": "refresh",
    "restore": "restore",
    "init": "init",
}


class GitLearningError(RuntimeError):
    """A safe, user-actionable Git integration error."""


def emit(payload: dict[str, Any]) -> None:
    print(json.dumps(payload, ensure_ascii=False, indent=2))


def run_git(
    args: list[str],
    cwd: Path,
    *,
    check: bool = True,
    timeout: int = GIT_TIMEOUT_SECONDS,
) -> subprocess.CompletedProcess[str]:
    try:
        completed = subprocess.run(
            ["git", *args],
            cwd=str(cwd),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            check=False,
        )
    except FileNotFoundError as exc:
        raise GitLearningError("Git integration unavailable: git executable was not found") from exc
    except subprocess.TimeoutExpired as exc:
        raise GitLearningError(f"Git command timed out after {timeout} seconds") from exc
    if check and completed.returncode != 0:
        detail = (completed.stderr or completed.stdout).strip()
        raise GitLearningError(detail or f"Git command failed with exit code {completed.returncode}")
    return completed


def run_git_bytes(args: list[str], cwd: Path) -> bytes:
    try:
        completed = subprocess.run(
            ["git", *args],
            cwd=str(cwd),
            capture_output=True,
            timeout=GIT_TIMEOUT_SECONDS,
            check=False,
        )
    except FileNotFoundError as exc:
        raise GitLearningError("Git integration unavailable: git executable was not found") from exc
    except subprocess.TimeoutExpired as exc:
        raise GitLearningError("Git command timed out") from exc
    if completed.returncode != 0:
        detail = completed.stderr.decode("utf-8", errors="replace").strip()
        raise GitLearningError(detail or "Git could not read the requested historical file")
    return completed.stdout


def git_version() -> str:
    completed = run_git(["--version"], Path.cwd())
    return completed.stdout.strip()


def find_git_root(path: Path) -> Path | None:
    completed = run_git(
        ["rev-parse", "--show-toplevel"], path, check=False
    )
    if completed.returncode != 0:
        return None
    return Path(completed.stdout.strip()).resolve()


def repository_config_path(learn_root: Path) -> Path:
    return learn_root / REPOSITORY_CONFIG


def load_repository_config(learn_root: Path) -> dict[str, Any]:
    path = repository_config_path(learn_root)
    if not path.is_file():
        return {"schema_version": ld.SCHEMA_VERSION, "mode": "legacy_project_local", "auto_commit": False}
    config = ld.require_object(ld.load_json(path), str(path))
    mode = config.get("mode")
    if mode not in {"personal_repository", "legacy_project_local", "disabled"}:
        raise GitLearningError(f"Invalid repository mode in {path}: {mode!r}")
    if not isinstance(config.get("auto_commit"), bool):
        raise GitLearningError(f"repository.json auto_commit must be true or false: {path}")
    return config


def write_machine_config(learn_root: Path, config_path: Path | None = None) -> Path:
    target = (config_path or ld.learning_home_config_path()).expanduser().resolve()
    target.parent.mkdir(parents=True, exist_ok=True)
    existing: dict[str, Any] = {}
    if target.is_file():
        existing = ld.require_object(ld.load_json(target), str(target))
    existing["learn_home"] = str(learn_root.resolve())
    descriptor, temp_name = tempfile.mkstemp(dir=str(target.parent), prefix=".learn-config-", suffix=".tmp")
    temp_path = Path(temp_name)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(ld.json_text(existing))
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_path, target)
    finally:
        if temp_path.exists():
            temp_path.unlink()
    return target


def merge_managed_gitignore(repo_root: Path) -> Path:
    target = repo_root / ".gitignore"
    current = target.read_text(encoding="utf-8-sig") if target.is_file() else ""
    begin_count = current.count(MANAGED_BEGIN)
    end_count = current.count(MANAGED_END)
    if begin_count != end_count or begin_count > 1:
        raise GitLearningError(
            f"Cannot safely update managed .gitignore section in {target}; repair duplicate or unmatched markers"
        )
    if begin_count == 1:
        start = current.index(MANAGED_BEGIN)
        end = current.index(MANAGED_END, start) + len(MANAGED_END)
        updated = current[:start] + MANAGED_GITIGNORE.rstrip("\n") + current[end:]
    else:
        separator = "" if not current else ("" if current.endswith("\n\n") else "\n" if current.endswith("\n") else "\n\n")
        updated = current + separator + MANAGED_GITIGNORE
    if not updated.endswith("\n"):
        updated += "\n"
    if updated != current:
        target.write_text(updated, encoding="utf-8", newline="\n")
    return target


def initial_index() -> dict[str, Any]:
    now = ld.iso_now()
    return {
        "schema_version": ld.SCHEMA_VERSION,
        "active_topic": None,
        "created_at": now,
        "updated_at": now,
        "topics": [],
    }


def initialize_personal_repository(
    repository_root: Path,
    *,
    config_path: Path | None = None,
    auto_commit: bool = True,
) -> dict[str, Any]:
    repo_root = repository_root.expanduser().resolve()
    existing_probe = repo_root if repo_root.exists() else repo_root.parent
    containing_root = find_git_root(existing_probe)
    if containing_root is not None and containing_root != repo_root and not (repo_root / ".git").exists():
        raise GitLearningError(
            f"Nested repository guard: {repo_root} is inside existing Git repository {containing_root}. "
            "Choose an independent Personal Learning Repository directory."
        )

    repo_root.mkdir(parents=True, exist_ok=True)
    learn_root = repo_root / ".learn"
    for relative in ("topics", "journals", "backups"):
        (learn_root / relative).mkdir(parents=True, exist_ok=True)
    index_path = learn_root / "index.json"
    if not index_path.exists():
        ld.write_json_atomic(index_path, initial_index(), expected_revision=None)

    repository_path = repository_config_path(learn_root)
    repository_data = {
        "schema_version": ld.SCHEMA_VERSION,
        "mode": "personal_repository",
        "auto_commit": auto_commit,
    }
    if repository_path.exists():
        existing = ld.require_object(ld.load_json(repository_path), str(repository_path))
        repository_data = copy.deepcopy(existing)
        repository_data.update(
            {"schema_version": ld.SCHEMA_VERSION, "mode": "personal_repository"}
        )
        repository_data.setdefault("auto_commit", auto_commit)
    ld.write_json_atomic(repository_path, repository_data)

    readme = repo_root / "README.md"
    if not readme.exists():
        readme.write_text(
            "# Personal Learning Repository\n\nManaged by learn.\n\nPrimary data: `.learn/`\n\nKeep this repository private.\n",
            encoding="utf-8",
            newline="\n",
        )
    gitignore = merge_managed_gitignore(repo_root)
    machine_config = write_machine_config(learn_root, config_path)

    version: str | None = None
    initialized_git = False
    git_status = "available"
    try:
        version = git_version()
        current_root = find_git_root(repo_root)
        if current_root is None:
            run_git(["init"], repo_root)
            initialized_git = True
            current_root = find_git_root(repo_root)
        if current_root != repo_root:
            raise GitLearningError(
                f"Repository root mismatch: expected {repo_root}, found {current_root}"
            )
    except GitLearningError as exc:
        git_status = "unavailable"
        return {
            "initialized": True,
            "learn_root": str(learn_root),
            "repository_root": str(repo_root),
            "machine_config": str(machine_config),
            "git_status": git_status,
            "git_error": str(exc),
            "snapshot": {"status": "unavailable", "reason": str(exc)},
        }

    snapshot = snapshot_operation(
        learn_root,
        operation_type="init",
        topic=None,
        outcome="import existing learning memory",
        candidates=initial_snapshot_candidates(learn_root),
        force_auto=True,
    )
    return {
        "initialized": True,
        "learn_root": str(learn_root),
        "repository_root": str(repo_root),
        "machine_config": str(machine_config),
        "git_status": git_status,
        "git_version": version,
        "git_initialized": initialized_git,
        "managed_gitignore": str(gitignore),
        "snapshot": snapshot,
    }


def import_personal_home(
    source: Path,
    destination_repository_root: Path,
    *,
    confirmed: bool,
    config_path: Path | None = None,
) -> dict[str, Any]:
    """Explicitly copy a legacy project-local .learn into an independent home."""
    source_learn = ld.resolve_explicit_learn_root(str(source))
    destination_root = destination_repository_root.expanduser().resolve()
    destination_learn = destination_root / ".learn"
    if not confirmed:
        return {
            "status": "confirmation_required",
            "source": str(source_learn),
            "destination": str(destination_learn),
            "mutation": "validate, back up, copy, migrate, configure, initialize Git, initial snapshot",
        }
    if destination_learn.exists():
        raise GitLearningError(
            f"Import destination already contains .learn and was not overwritten: {destination_learn}"
        )

    states = ld.load_states(source_learn)
    if not states:
        raise GitLearningError("Legacy .learn has no Topic states to import")
    supported = ld.MIGRATABLE_VERSIONS | {ld.SCHEMA_VERSION}
    unsupported = [
        f"{path}:{state.get('schema_version')!r}"
        for path, state in states
        if state.get("schema_version") not in supported
    ]
    if unsupported:
        raise GitLearningError("Unsupported source schema: " + ", ".join(unsupported))
    index_path = source_learn / "index.json"
    if index_path.exists():
        ld.require_object(ld.load_json(index_path), str(index_path))
    source_artifacts = [
        path
        for state_path, _ in states
        for path in (
            state_path.parent / "sources" / "registry.json",
            state_path.parent / "sources" / "index.json",
        )
        if path.is_file()
    ]
    backup = ld.create_backup(
        source_learn,
        [path for path, _ in states],
        include_index=index_path.is_file(),
        moment=ld.real_now(),
        from_schemas={str(state.get("schema_version")) for _, state in states},
        extra_paths=source_artifacts,
    )

    destination_root.mkdir(parents=True, exist_ok=True)
    shutil.copytree(source_learn, destination_learn)
    migration_output = io.StringIO()
    with redirect_stdout(migration_output):
        migration_code = ld.command_migrate(
            argparse.Namespace(
                learn_root=str(destination_learn),
                start=None,
                max_parent_levels=8,
            )
        )
    if migration_code != 0:
        raise GitLearningError(
            f"Copied Learning Home migration failed; source remains at {source_learn}"
        )
    errors, warnings = validate_learning_repository(destination_learn)
    if errors:
        raise GitLearningError(
            "Copied Learning Home validation failed; source was preserved: "
            + "; ".join(errors)
        )
    initialized = initialize_personal_repository(
        destination_root,
        config_path=config_path,
        auto_commit=True,
    )
    return {
        "status": "imported",
        "source": str(source_learn),
        "source_backup": str(backup),
        "destination": str(destination_learn),
        "migration": json.loads(migration_output.getvalue()),
        "validation_warnings": warnings,
        "repository": initialized,
    }


def normalize_candidate(learn_root: Path, raw: str | Path, repo_root: Path) -> Path:
    candidate = Path(raw)
    if not candidate.is_absolute():
        normalized = str(raw).replace("\\", "/")
        candidate = repo_root / normalized if normalized.startswith(".learn/") or normalized in {"README.md", ".gitignore"} else learn_root / normalized
    resolved = candidate.resolve()
    allowed_repo_files = {(repo_root / "README.md").resolve(), (repo_root / ".gitignore").resolve()}
    if resolved in allowed_repo_files:
        return resolved
    try:
        resolved.relative_to(learn_root.resolve())
    except ValueError as exc:
        raise GitLearningError(f"Commit candidate escapes .learn: {raw}") from exc
    return resolved


def source_policy_map(learn_root: Path) -> dict[Path, str]:
    policies: dict[Path, str] = {}
    for registry_path in sorted((learn_root / "topics").glob("*/sources/registry.json")):
        try:
            registry = ld.require_object(ld.load_json(registry_path), str(registry_path))
        except ld.LearnDataError:
            continue
        for source in registry.get("sources", []):
            if not isinstance(source, dict) or not isinstance(source.get("relative_path"), str):
                continue
            try:
                path = ld.resolve_learn_relative(learn_root, source["relative_path"]).resolve()
            except ld.LearnDataError:
                continue
            policies[path] = str(source.get("sync_policy") or "local_only")
    return policies


def is_derived_or_local_only(path: Path, learn_root: Path, policies: dict[Path, str]) -> tuple[bool, str | None]:
    try:
        relative = path.resolve().relative_to(learn_root.resolve()).as_posix()
    except ValueError:
        return False, None
    parts = relative.lower().split("/")
    if relative == "repository.json":
        return False, None
    if "backups" in parts:
        return True, "transaction backup stays local"
    if "__pycache__" in parts or path.suffix.lower() in {".pyc", ".pyo", ".class", ".o", ".obj", ".log"}:
        return True, "derived or compiled output"
    if any(part in {"tmp", "temp", "logs"} for part in parts):
        return True, "runtime temporary data"
    if len(parts) >= 2 and parts[-2:] == ["sources", "index.json"]:
        return True, "rebuildable Source index"
    source_policy = policies.get(path.resolve())
    if source_policy in {"metadata_only", "local_only"}:
        return True, f"Source sync_policy={source_policy}"
    if "sources" in parts and "materials" in parts and source_policy != "tracked":
        return True, "raw Source material is local_only by default"
    return False, None


def initial_snapshot_candidates(learn_root: Path) -> list[Path]:
    repo_root = learn_root.parent.resolve()
    policies = source_policy_map(learn_root)
    candidates = [repo_root / "README.md", repo_root / ".gitignore"]
    for path in sorted(learn_root.rglob("*")):
        if not path.is_file():
            continue
        excluded, _ = is_derived_or_local_only(path, learn_root, policies)
        if not excluded:
            candidates.append(path)
    return candidates


def filter_candidates(learn_root: Path, raw_candidates: Iterable[str | Path]) -> tuple[list[Path], list[dict[str, str]]]:
    repo_root = find_git_root(learn_root)
    if repo_root is None:
        raise GitLearningError("Learning Home is not inside a Git repository")
    policies = source_policy_map(learn_root)
    included: list[Path] = []
    excluded: list[dict[str, str]] = []
    seen: set[Path] = set()
    for raw in raw_candidates:
        path = normalize_candidate(learn_root, raw, repo_root)
        if path in seen:
            continue
        seen.add(path)
        is_excluded, reason = is_derived_or_local_only(path, learn_root, policies)
        if is_excluded:
            excluded.append({"path": str(path), "reason": str(reason)})
            continue
        included.append(path)
    return included, excluded


def is_high_risk_filename(path: Path) -> str | None:
    name = path.name
    lower = name.lower()
    if lower == ".env.example" or (lower.startswith(".env.") and lower.endswith(".example")):
        return None
    if lower in HIGH_RISK_EXACT_NAMES:
        return "high-risk secret filename"
    for pattern in HIGH_RISK_NAME_PATTERNS:
        if pattern.fullmatch(name):
            return "high-risk secret filename"
    return None


def redact_match(value: str) -> str:
    compact = value.replace("\n", " ").strip()
    if len(compact) <= 8:
        return "[redacted]"
    return f"{compact[:3]}...{compact[-4:]}"


def safety_scan(paths: Iterable[Path]) -> list[dict[str, str]]:
    findings: list[dict[str, str]] = []
    for path in paths:
        filename_reason = is_high_risk_filename(path)
        if filename_reason:
            findings.append({"path": str(path), "reason": filename_reason, "preview": "[redacted]"})
            continue
        if not path.exists():
            continue
        size = path.stat().st_size
        if size > MAX_TRACKED_FILE_BYTES:
            findings.append(
                {
                    "path": str(path),
                    "reason": f"candidate exceeds {MAX_TRACKED_FILE_BYTES} bytes",
                    "preview": "[not read]",
                }
            )
            continue
        payload = path.read_bytes()
        if b"\0" in payload:
            continue
        text = payload.decode("utf-8", errors="replace")
        for label, pattern in SECRET_PATTERNS:
            match = pattern.search(text)
            if match:
                findings.append(
                    {
                        "path": str(path),
                        "reason": label,
                        "preview": redact_match(match.group(0)),
                    }
                )
                break
    return findings


def validate_learning_repository(learn_root: Path) -> tuple[list[str], list[str]]:
    errors, warnings = ld.validate_all(learn_root)
    for state_path in ld.topic_state_paths(learn_root):
        topic_id = state_path.parent.name
        registry, _ = sd.load_registry(learn_root, topic_id)
        if registry is None:
            errors.append(f"{sd.registry_relative_path(topic_id)}: Source Registry is missing")
            continue
        registry_errors, registry_warnings = sd.validate_registry(learn_root, topic_id, registry)
        errors.extend(registry_errors)
        warnings.extend(registry_warnings)
    return errors, warnings


def repo_relative(repo_root: Path, path: Path) -> str:
    try:
        return path.resolve().relative_to(repo_root.resolve()).as_posix()
    except ValueError as exc:
        raise GitLearningError(f"Candidate is outside repository root: {path}") from exc


def strip_volatile_json(value: Any) -> Any:
    if isinstance(value, dict):
        return {
            key: strip_volatile_json(item)
            for key, item in value.items()
            if key not in VOLATILE_JSON_KEYS
        }
    if isinstance(value, list):
        return [strip_volatile_json(item) for item in value]
    return value


def historical_bytes(repo_root: Path, relative: str) -> bytes | None:
    head = run_git(["rev-parse", "--verify", "HEAD"], repo_root, check=False)
    if head.returncode != 0:
        return None
    completed = subprocess.run(
        ["git", "show", f"HEAD:{relative}"],
        cwd=str(repo_root),
        capture_output=True,
        timeout=GIT_TIMEOUT_SECONDS,
        check=False,
    )
    return completed.stdout if completed.returncode == 0 else None


def candidate_has_material_change(repo_root: Path, path: Path) -> bool:
    relative = repo_relative(repo_root, path)
    before = historical_bytes(repo_root, relative)
    if not path.exists():
        return before is not None
    after = path.read_bytes()
    if before is None:
        return True
    if before == after:
        return False
    if path.suffix.lower() == ".json":
        try:
            old_value = strip_volatile_json(json.loads(before.decode("utf-8-sig")))
            new_value = strip_volatile_json(json.loads(after.decode("utf-8-sig")))
            return old_value != new_value
        except (UnicodeDecodeError, json.JSONDecodeError):
            return True
    return True


def commit_identity_ready(repo_root: Path) -> tuple[bool, str | None]:
    name = run_git(["config", "--get", "user.name"], repo_root, check=False).stdout.strip()
    email = run_git(["config", "--get", "user.email"], repo_root, check=False).stdout.strip()
    if not name or not email:
        return False, "Git snapshot blocked: configure real user.name and user.email; no identity was invented"
    return True, None


def sanitize_outcome(outcome: str) -> str:
    text = " ".join(outcome.replace("\r", " ").replace("\n", " ").split()).strip()
    if not text:
        raise GitLearningError("Meaningful snapshot outcome must be non-empty")
    text = re.sub(r"(?i)\bmaster(?:ed|y)?\b", "study", text)
    text = text.replace("精通", "学习").replace("掌握", "学习")
    return text[:120]


def commit_message(operation_type: str, topic: str | None, outcome: str) -> str:
    if operation_type not in OPERATION_TYPES:
        raise GitLearningError(f"Unsupported learning operation type: {operation_type}")
    if operation_type == "init":
        return "init: import existing learning memory"
    if not topic or not ld.SLUG_PATTERN.fullmatch(topic):
        raise GitLearningError("Meaningful learning snapshot needs a valid Topic id")
    return f"{OPERATION_TYPES[operation_type]}({topic}): {sanitize_outcome(outcome)}"


def snapshot_operation(
    learn_root: Path,
    *,
    operation_type: str,
    topic: str | None,
    outcome: str,
    candidates: Iterable[str | Path],
    force_auto: bool = False,
) -> dict[str, Any]:
    learning_root = learn_root.resolve()
    try:
        config = load_repository_config(learning_root)
        if config.get("mode") == "disabled" or (not force_auto and not config.get("auto_commit", False)):
            return {"status": "disabled", "learning": "success", "committed": False}
        if config.get("mode") != "personal_repository":
            return {
                "status": "disabled",
                "learning": "success",
                "committed": False,
                "reason": "legacy project-local .learn is not auto-initialized as a nested repository",
            }
        git_version()
        repo_root = find_git_root(learning_root)
        if repo_root is None:
            raise GitLearningError("Personal Learning Home has no Git repository")
        if repo_root != learning_root.parent.resolve():
            raise GitLearningError(
                f"Nested repository guard: expected Personal Repository root {learning_root.parent}, found {repo_root}"
            )
        errors, warnings = validate_learning_repository(learning_root)
        if errors:
            return {
                "status": "blocked",
                "learning": "success",
                "committed": False,
                "reason": "learning validation failed",
                "errors": errors,
                "warnings": warnings,
            }
        included, excluded = filter_candidates(learning_root, candidates)
        if not included:
            return {
                "status": "no_candidates",
                "learning": "success",
                "committed": False,
                "excluded": excluded,
            }
        findings = safety_scan(included)
        if findings:
            return {
                "status": "blocked",
                "learning": "success",
                "committed": False,
                "reason": "pre-commit safety guard found candidate risks",
                "findings": findings,
                "excluded": excluded,
            }
        material = [path for path in included if candidate_has_material_change(repo_root, path)]
        if not material and operation_type != "init":
            return {
                "status": "no_meaningful_change",
                "learning": "success",
                "committed": False,
                "excluded": excluded,
            }
        candidate_relative = [repo_relative(repo_root, path) for path in included]
        staged = {
            line.strip()
            for line in run_git(["diff", "--cached", "--name-only"], repo_root).stdout.splitlines()
            if line.strip()
        }
        unrelated_staged = sorted(staged - set(candidate_relative))
        if unrelated_staged:
            return {
                "status": "blocked",
                "learning": "success",
                "committed": False,
                "reason": "unrelated pre-staged files would be included",
                "unrelated_staged": unrelated_staged,
            }
        identity_ready, identity_error = commit_identity_ready(repo_root)
        if not identity_ready:
            return {
                "status": "pending",
                "learning": "success",
                "committed": False,
                "reason": identity_error,
            }
        # Explicit path list is a contract: never replace this with `git add .`.
        run_git(["add", "-f", "--", *candidate_relative], repo_root)
        if run_git(["diff", "--cached", "--quiet"], repo_root, check=False).returncode == 0:
            return {
                "status": "no_change",
                "learning": "success",
                "committed": False,
                "excluded": excluded,
            }
        subject = commit_message(operation_type, topic, outcome)
        body = (
            "Outcome:\n"
            f"- {sanitize_outcome(outcome)}\n\n"
            "Evidence:\n"
            "- learning persistence validated\n"
            "- commit candidates passed safety guard"
        )
        completed = run_git(["commit", "-m", subject, "-m", body], repo_root, check=False)
        if completed.returncode != 0:
            detail = (completed.stderr or completed.stdout).strip()
            return {
                "status": "failed",
                "learning": "success",
                "committed": False,
                "reason": detail or "Git commit failed; learning files remain intact",
            }
        sha = run_git(["rev-parse", "HEAD"], repo_root).stdout.strip()
        return {
            "status": "committed",
            "learning": "success",
            "committed": True,
            "commit": sha,
            "message": subject,
            "files": candidate_relative,
            "excluded": excluded,
        }
    except GitLearningError as exc:
        return {
            "status": "unavailable",
            "learning": "success",
            "committed": False,
            "reason": str(exc),
        }


def repository_status(learn_root: Path) -> dict[str, Any]:
    config = load_repository_config(learn_root)
    try:
        version = git_version()
        repo_root = find_git_root(learn_root)
        if repo_root is None:
            return {"versioning": "unavailable", "mode": config.get("mode"), "reason": "no Git repository"}
        branch = run_git(["branch", "--show-current"], repo_root).stdout.strip() or None
        porcelain = run_git(["status", "--porcelain=v1"], repo_root).stdout.splitlines()
        conflicts = [line[3:] for line in porcelain if len(line) >= 3 and line[:2] in {"UU", "AA", "DD", "AU", "UA", "DU", "UD"}]
        remotes = [line for line in run_git(["remote"], repo_root).stdout.splitlines() if line]
        upstream = run_git(["rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{upstream}"], repo_root, check=False)
        ahead = behind = None
        upstream_name = upstream.stdout.strip() if upstream.returncode == 0 else None
        if upstream_name:
            counts = run_git(["rev-list", "--left-right", "--count", f"{upstream_name}...HEAD"], repo_root).stdout.split()
            if len(counts) == 2:
                behind, ahead = int(counts[0]), int(counts[1])
        return {
            "versioning": "available",
            "git_version": version,
            "mode": config.get("mode"),
            "auto_commit": config.get("auto_commit"),
            "repository_root": str(repo_root),
            "branch": branch,
            "dirty": bool(porcelain),
            "changes": porcelain,
            "conflicts": conflicts,
            "remotes": remotes,
            "upstream": upstream_name,
            "ahead": ahead,
            "behind": behind,
        }
    except GitLearningError as exc:
        return {"versioning": "unavailable", "mode": config.get("mode"), "reason": str(exc)}


def manual_push(learn_root: Path, remote: str | None = None) -> dict[str, Any]:
    status = repository_status(learn_root)
    if status.get("versioning") != "available":
        return {"status": "blocked", "reason": status.get("reason", "versioning unavailable")}
    if status.get("conflicts"):
        return {"status": "blocked", "reason": "unresolved conflicts", "conflicts": status["conflicts"]}
    remotes = status.get("remotes", [])
    selected = remote or (remotes[0] if len(remotes) == 1 else None)
    if not selected or selected not in remotes:
        return {
            "status": "blocked",
            "reason": "No unambiguous remote is configured; current history is local only",
            "privacy_warning": "Use a private remote and verify its visibility yourself.",
        }
    repo_root = Path(status["repository_root"])
    branch = status.get("branch")
    if not branch:
        return {"status": "blocked", "reason": "No current branch is available to push"}
    args = ["push", selected, branch]
    completed = run_git(args, repo_root, check=False, timeout=120)
    return {
        "status": "pushed" if completed.returncode == 0 else "failed",
        "remote": selected,
        "branch": branch,
        "reason": None if completed.returncode == 0 else (completed.stderr or completed.stdout).strip(),
        "privacy_warning": "Remote visibility was not verified; Personal Learning repositories should be private.",
    }


def manual_pull(learn_root: Path) -> dict[str, Any]:
    status = repository_status(learn_root)
    if status.get("versioning") != "available":
        return {"status": "blocked", "reason": status.get("reason", "versioning unavailable")}
    if status.get("dirty"):
        return {
            "status": "blocked",
            "reason": "Local learning changes are present; validate and snapshot them before pull",
            "changes": status.get("changes"),
        }
    if not status.get("upstream"):
        return {"status": "blocked", "reason": "No upstream branch is configured"}
    if (status.get("ahead") or 0) > 0 and (status.get("behind") or 0) > 0:
        return {
            "status": "blocked",
            "reason": "Local and remote history diverged; no destructive or automatic side selection was performed",
        }
    repo_root = Path(status["repository_root"])
    completed = run_git(["pull", "--ff-only"], repo_root, check=False, timeout=120)
    return {
        "status": "pulled" if completed.returncode == 0 else "blocked",
        "reason": None if completed.returncode == 0 else (completed.stderr or completed.stdout).strip(),
    }


def merge_markdown_three_way(base: str, ours: str, theirs: str) -> str:
    """Merge disjoint Markdown section edits and reject same-section conflicts."""
    if ours == base:
        return theirs
    if theirs == base or ours == theirs:
        return ours
    base_title, base_sections = ld.parse_markdown_sections(base)
    ours_title, ours_sections = ld.parse_markdown_sections(ours)
    theirs_title, theirs_sections = ld.parse_markdown_sections(theirs)
    if ours_title != base_title and theirs_title != base_title and ours_title != theirs_title:
        raise ld.MergeConflict("Concurrent Markdown document-title edits conflict")
    title = theirs_title if ours_title == base_title else ours_title

    def section_map(sections: list[dict[str, Any]]) -> dict[tuple[tuple[int, str], ...], dict[str, Any]]:
        return {section["path"]: section for section in sections}

    base_map = section_map(base_sections)
    ours_map = section_map(ours_sections)
    theirs_map = section_map(theirs_sections)
    updates: list[dict[str, Any]] = []
    for path, base_section in base_map.items():
        theirs_section = theirs_map.get(path)
        ours_section = ours_map.get(path)
        if theirs_section is None:
            if ours_section is not None:
                raise ld.MergeConflict(
                    f"Markdown section deletion needs user choice at {ld.markdown_path_label(path)}"
                )
            continue
        if theirs_section["body"] == base_section["body"]:
            continue
        if ours_section is None:
            raise ld.MergeConflict(
                f"Markdown section changed after local deletion at {ld.markdown_path_label(path)}"
            )
        if ours_section["body"] != base_section["body"] and ours_section["body"] != theirs_section["body"]:
            raise ld.MergeConflict(
                f"Concurrent Markdown Section edits conflict at {ld.markdown_path_label(path)}"
            )
        updates.append(
            {
                "path": ld.markdown_path_payload(path),
                "mode": "replace",
                "expected_sha256": ld.markdown_body_hash(ours_section["body"]),
                "content": theirs_section["body"],
            }
        )
    for path, theirs_section in theirs_map.items():
        if path in base_map:
            continue
        ours_section = ours_map.get(path)
        if ours_section is not None and ours_section["body"] != theirs_section["body"]:
            raise ld.MergeConflict(
                f"Concurrent Markdown Section additions conflict at {ld.markdown_path_label(path)}"
            )
        if ours_section is None:
            updates.append(
                {
                    "path": ld.markdown_path_payload(path),
                    "mode": "replace",
                    "expected_sha256": None,
                    "content": theirs_section["body"],
                }
            )
    if not updates:
        return ours
    merged, _ = ld.apply_markdown_updates(
        ours,
        {"document_title": title, "sections": updates},
        ld.real_now(),
    )
    return merged


def conflict_stage_bytes(repo_root: Path, stage: int, relative: str) -> bytes | None:
    completed = subprocess.run(
        ["git", "show", f":{stage}:{relative}"],
        cwd=str(repo_root),
        capture_output=True,
        timeout=GIT_TIMEOUT_SECONDS,
        check=False,
    )
    return completed.stdout if completed.returncode == 0 else None


def resolve_structured_conflicts(
    learn_root: Path, requested_paths: Iterable[str] | None = None
) -> dict[str, Any]:
    """Resolve only structurally non-conflicting JSON/Markdown additions."""
    repo_root = find_git_root(learn_root)
    if repo_root is None:
        raise GitLearningError("No Git repository is available")
    unmerged = [
        line.strip()
        for line in run_git(["diff", "--name-only", "--diff-filter=U"], repo_root).stdout.splitlines()
        if line.strip()
    ]
    requested: set[str] | None = None
    if requested_paths:
        requested = {
            repo_relative(repo_root, normalize_candidate(learn_root, raw, repo_root))
            for raw in requested_paths
        }
    resolved: list[str] = []
    blocked: list[dict[str, str]] = []
    for relative in unmerged:
        if requested is not None and relative not in requested:
            continue
        target = (repo_root / relative).resolve()
        try:
            target.relative_to(learn_root.resolve())
        except ValueError:
            blocked.append({"path": relative, "reason": "conflict is outside .learn"})
            continue
        if target.suffix.lower() not in {".json", ".md"}:
            blocked.append({"path": relative, "reason": "file type needs user-directed recovery"})
            continue
        base_bytes = conflict_stage_bytes(repo_root, 1, relative)
        ours_bytes = conflict_stage_bytes(repo_root, 2, relative)
        theirs_bytes = conflict_stage_bytes(repo_root, 3, relative)
        if ours_bytes is None or theirs_bytes is None:
            blocked.append({"path": relative, "reason": "delete/modify conflict needs user choice"})
            continue
        try:
            if target.suffix.lower() == ".json":
                base_value = json.loads((base_bytes or b"{}").decode("utf-8-sig"))
                ours_value = json.loads(ours_bytes.decode("utf-8-sig"))
                theirs_value = json.loads(theirs_bytes.decode("utf-8-sig"))
                merged_value = ld.merge_three_way(base_value, ours_value, theirs_value)
                payload = ld.json_text(merged_value).encode("utf-8")
            else:
                payload = merge_markdown_three_way(
                    (base_bytes or b"").decode("utf-8-sig"),
                    ours_bytes.decode("utf-8-sig"),
                    theirs_bytes.decode("utf-8-sig"),
                ).encode("utf-8")
            write_bytes_atomic(target, payload)
            run_git(["add", "--", relative], repo_root)
            resolved.append(relative)
        except (UnicodeDecodeError, json.JSONDecodeError, ld.MergeConflict, ld.LearnDataError) as exc:
            blocked.append({"path": relative, "reason": str(exc)})
    remaining = [
        line.strip()
        for line in run_git(["diff", "--name-only", "--diff-filter=U"], repo_root).stdout.splitlines()
        if line.strip()
    ]
    validation: dict[str, Any] | None = None
    if not remaining:
        errors, warnings = validate_learning_repository(learn_root)
        validation = {"valid": not errors, "errors": errors, "warnings": warnings}
    validation_failed = validation is not None and not validation["valid"]
    return {
        "status": (
            "blocked"
            if remaining or validation_failed
            else "resolved"
            if resolved
            else "clean"
        ),
        "resolved": resolved,
        "blocked": blocked,
        "remaining": remaining,
        "validation": validation,
        "committed": False,
    }


def history(learn_root: Path, path: str | None = None, limit: int = 20) -> dict[str, Any]:
    repo_root = find_git_root(learn_root)
    if repo_root is None:
        raise GitLearningError("No Git history is available")
    args = ["log", f"--max-count={limit}", "--date=iso-strict", "--pretty=format:%H%x09%ad%x09%s"]
    if path:
        target = normalize_candidate(learn_root, path, repo_root)
        args.extend(["--", repo_relative(repo_root, target)])
    lines = []
    for raw in run_git(args, repo_root).stdout.splitlines():
        fields = raw.split("\t", 2)
        if len(fields) == 3:
            lines.append({"commit": fields[0], "date": fields[1], "message": fields[2]})
    return {"repository_root": str(repo_root), "path": path, "history": lines}


def commit_diff(learn_root: Path, commit: str, path: str | None = None) -> dict[str, Any]:
    repo_root = find_git_root(learn_root)
    if repo_root is None:
        raise GitLearningError("No Git history is available")
    args = ["show", "--format=fuller", "--stat", "--patch", commit]
    if path:
        target = normalize_candidate(learn_root, path, repo_root)
        args.extend(["--", repo_relative(repo_root, target)])
    result = run_git(args, repo_root)
    return {"commit": commit, "path": path, "diff": result.stdout}


def recovery_backup_path(learn_root: Path, relative: str) -> Path:
    moment = ld.real_now()
    root = learn_root / "backups" / f"recovery-{moment.strftime('%Y%m%d-%H%M%S%z')}"
    counter = 2
    while root.exists():
        root = learn_root / "backups" / f"recovery-{moment.strftime('%Y%m%d-%H%M%S%z')}-{counter}"
        counter += 1
    target = root / Path(relative.replace("/", os.sep))
    target.parent.mkdir(parents=True, exist_ok=True)
    return target


def write_bytes_atomic(path: Path, payload: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temp_name = tempfile.mkstemp(dir=str(path.parent), prefix=f".{path.name}.", suffix=".tmp")
    temp_path = Path(temp_name)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_path, path)
    finally:
        if temp_path.exists():
            temp_path.unlink()


def restore_file(
    learn_root: Path,
    *,
    commit: str,
    path: str,
    confirmed: bool,
) -> dict[str, Any]:
    if not confirmed:
        return {"status": "confirmation_required", "path": path, "commit": commit}
    repo_root = find_git_root(learn_root)
    if repo_root is None:
        raise GitLearningError("No Git repository is available for recovery")
    target = normalize_candidate(learn_root, path, repo_root)
    relative_repo = repo_relative(repo_root, target)
    relative_learn = target.relative_to(learn_root.resolve()).as_posix()
    historical = run_git_bytes(["show", f"{commit}:{relative_repo}"], repo_root)
    existed = target.exists()
    current = target.read_bytes() if existed else None
    backup = recovery_backup_path(learn_root, relative_learn)
    if current is not None:
        write_bytes_atomic(backup, current)
    else:
        backup.parent.mkdir(parents=True, exist_ok=True)
        (backup.parent / f"{backup.name}.missing").write_text("Target did not exist before recovery.\n", encoding="utf-8")
    write_bytes_atomic(target, historical)
    errors, warnings = validate_learning_repository(learn_root)
    if errors:
        if current is None:
            target.unlink(missing_ok=True)
        else:
            write_bytes_atomic(target, current)
        return {
            "status": "rolled_back",
            "reason": "Restored file failed learning validation; current file was recovered from backup",
            "backup": str(backup),
            "errors": errors,
            "warnings": warnings,
        }
    topic = None
    parts = relative_learn.split("/")
    if len(parts) >= 2 and parts[0] == "topics":
        topic = parts[1]
    snapshot = snapshot_operation(
        learn_root,
        operation_type="restore",
        topic=topic,
        outcome=f"restore {relative_learn} from {commit[:12]}",
        candidates=[target],
    )
    return {
        "status": "restored",
        "path": relative_learn,
        "commit": commit,
        "backup": str(backup),
        "validation_warnings": warnings,
        "snapshot": snapshot,
    }


def restore_topic(
    learn_root: Path,
    *,
    commit: str,
    topic: str,
    confirmed: bool,
) -> dict[str, Any]:
    learn_root = learn_root.resolve()
    if not ld.SLUG_PATTERN.fullmatch(topic):
        raise GitLearningError(f"Invalid Topic id: {topic!r}")
    if not confirmed:
        return {"status": "confirmation_required", "topic": topic, "commit": commit}
    repo_root = find_git_root(learn_root)
    if repo_root is None:
        raise GitLearningError("No Git repository is available for recovery")
    repo_prefix = f".learn/topics/{topic}/"
    listing = run_git(
        ["ls-tree", "-r", "--name-only", commit, "--", repo_prefix], repo_root
    ).stdout.splitlines()
    historical_paths = [line.strip() for line in listing if line.strip().startswith(repo_prefix)]
    if not historical_paths:
        raise GitLearningError(f"Commit {commit} has no Topic {topic!r}")

    current_topic = learn_root / "topics" / topic
    current_files = [path for path in current_topic.rglob("*") if path.is_file()] if current_topic.exists() else []
    marker = recovery_backup_path(learn_root, f"topics/{topic}/.topic-restore")
    backup_topic = marker.parent
    backup_topic.parent.mkdir(parents=True, exist_ok=True)
    if current_topic.exists():
        shutil.copytree(current_topic, backup_topic, dirs_exist_ok=True)
        shutil.rmtree(current_topic)
    current_topic.mkdir(parents=True, exist_ok=True)

    restored_files: list[Path] = []
    try:
        for relative_repo in historical_paths:
            suffix = relative_repo[len(repo_prefix) :]
            target = (current_topic / Path(suffix.replace("/", os.sep))).resolve()
            try:
                target.relative_to(current_topic.resolve())
            except ValueError as exc:
                raise GitLearningError(f"Unsafe historical Topic path: {relative_repo}") from exc
            write_bytes_atomic(
                target, run_git_bytes(["show", f"{commit}:{relative_repo}"], repo_root)
            )
            restored_files.append(target)
        errors, warnings = validate_learning_repository(learn_root)
        if errors:
            raise GitLearningError("; ".join(errors))
    except (GitLearningError, OSError) as exc:
        shutil.rmtree(current_topic, ignore_errors=True)
        if backup_topic.exists():
            shutil.copytree(backup_topic, current_topic)
        return {
            "status": "rolled_back",
            "topic": topic,
            "reason": f"Topic restore failed validation and current data was recovered: {exc}",
            "backup": str(backup_topic),
        }

    snapshot = snapshot_operation(
        learn_root,
        operation_type="restore",
        topic=topic,
        outcome=f"restore Topic from {commit[:12]}",
        candidates=[*current_files, *restored_files],
    )
    return {
        "status": "restored",
        "topic": topic,
        "commit": commit,
        "backup": str(backup_topic),
        "restored_files": [path.relative_to(learn_root).as_posix() for path in restored_files],
        "validation_warnings": warnings,
        "snapshot": snapshot,
    }


def configure_auto_commit(learn_root: Path, enabled: bool) -> dict[str, Any]:
    path = repository_config_path(learn_root)
    config = load_repository_config(learn_root)
    if config.get("mode") != "personal_repository":
        raise GitLearningError("Auto commit can only be configured for an initialized Personal Repository")
    config["schema_version"] = ld.SCHEMA_VERSION
    config["auto_commit"] = enabled
    ld.write_json_atomic(path, config)
    return {"auto_commit": enabled, "path": str(path)}


def add_discovery_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--learn-root")
    parser.add_argument("--start")
    parser.add_argument("--max-parent-levels", type=int, default=8, choices=range(0, 33))


def resolved_from_args(args: argparse.Namespace) -> Path:
    learn_root, _ = ld.discover_learn_root(args.learn_root, args.start, args.max_parent_levels)
    return learn_root


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    initialize = subparsers.add_parser("init", help="Initialize one independent Personal Learning Repository")
    initialize.add_argument("--repository-root", required=True)
    initialize.add_argument("--config-path")
    initialize.add_argument("--no-auto-commit", action="store_true")

    import_home = subparsers.add_parser(
        "import-home", help="Explicitly copy and migrate a legacy .learn into a Personal Repository"
    )
    import_home.add_argument("--source", required=True)
    import_home.add_argument("--repository-root", required=True)
    import_home.add_argument("--config-path")
    import_home.add_argument("--confirm", action="store_true")

    status = subparsers.add_parser("status", help="Show local repository and sync status")
    add_discovery_arguments(status)

    snapshot = subparsers.add_parser("snapshot", help="Commit one validated meaningful learning operation")
    add_discovery_arguments(snapshot)
    snapshot.add_argument("--type", required=True, choices=sorted(OPERATION_TYPES))
    snapshot.add_argument("--topic")
    snapshot.add_argument("--outcome", required=True)
    snapshot.add_argument("--candidate", action="append", required=True)

    toggle = subparsers.add_parser("auto-commit", help="Enable or disable automatic local snapshots")
    add_discovery_arguments(toggle)
    toggle.add_argument("--enabled", required=True, choices=("true", "false"))

    push = subparsers.add_parser("push", help="Explicitly push current branch")
    add_discovery_arguments(push)
    push.add_argument("--remote")

    pull = subparsers.add_parser("pull", help="Explicitly pull fast-forward-only after safety checks")
    add_discovery_arguments(pull)

    resolve = subparsers.add_parser(
        "resolve-conflicts", help="Resolve only structurally disjoint .learn JSON/Markdown conflicts"
    )
    add_discovery_arguments(resolve)
    resolve.add_argument("--path", action="append")

    log = subparsers.add_parser("history", help="Show recent meaningful learning commits")
    add_discovery_arguments(log)
    log.add_argument("--path")
    log.add_argument("--limit", type=int, default=20, choices=range(1, 101))

    diff = subparsers.add_parser("diff", help="Show one historical commit diff")
    add_discovery_arguments(diff)
    diff.add_argument("--commit", required=True)
    diff.add_argument("--path")

    restore = subparsers.add_parser("restore-file", help="Restore one confirmed .learn file with backup and validation")
    add_discovery_arguments(restore)
    restore.add_argument("--commit", required=True)
    restore.add_argument("--path", required=True)
    restore.add_argument("--confirm", action="store_true")

    restore_topic_parser = subparsers.add_parser(
        "restore-topic", help="Restore one confirmed Topic tree with backup and validation"
    )
    add_discovery_arguments(restore_topic_parser)
    restore_topic_parser.add_argument("--commit", required=True)
    restore_topic_parser.add_argument("--topic", required=True)
    restore_topic_parser.add_argument("--confirm", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "init":
            result = initialize_personal_repository(
                Path(args.repository_root),
                config_path=Path(args.config_path) if args.config_path else None,
                auto_commit=not args.no_auto_commit,
            )
        elif args.command == "import-home":
            result = import_personal_home(
                Path(args.source),
                Path(args.repository_root),
                confirmed=args.confirm,
                config_path=Path(args.config_path) if args.config_path else None,
            )
        else:
            learn_root = resolved_from_args(args)
            if args.command == "status":
                result = repository_status(learn_root)
            elif args.command == "snapshot":
                result = snapshot_operation(
                    learn_root,
                    operation_type=args.type,
                    topic=args.topic,
                    outcome=args.outcome,
                    candidates=args.candidate,
                )
            elif args.command == "auto-commit":
                result = configure_auto_commit(learn_root, args.enabled == "true")
            elif args.command == "push":
                result = manual_push(learn_root, args.remote)
            elif args.command == "pull":
                result = manual_pull(learn_root)
            elif args.command == "resolve-conflicts":
                result = resolve_structured_conflicts(learn_root, args.path)
            elif args.command == "history":
                result = history(learn_root, args.path, args.limit)
            elif args.command == "diff":
                result = commit_diff(learn_root, args.commit, args.path)
            elif args.command == "restore-file":
                result = restore_file(
                    learn_root,
                    commit=args.commit,
                    path=args.path,
                    confirmed=args.confirm,
                )
            else:
                result = restore_topic(
                    learn_root,
                    commit=args.commit,
                    topic=args.topic,
                    confirmed=args.confirm,
                )
        emit(result)
        return 0
    except (GitLearningError, ld.LearnDataError) as exc:
        emit({"status": "blocked", "error": str(exc), "command": args.command})
        return 2


if __name__ == "__main__":
    sys.exit(main())
