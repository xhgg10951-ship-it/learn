#!/usr/bin/env python3
"""Deterministic helpers for the V0.6.5-alpha personal learning repository.

The script handles discovery, safe migration, optimistic JSON commits,
section-aware Markdown merges, Topic index synchronization, real-time values,
due-item selection, and structural validation. Knowledge content and learning
judgments remain the responsibility of the learning skills.
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
import time
from contextlib import contextmanager
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any


SCHEMA_VERSION = "0.6.5-alpha"
LEGACY_VERSION = "0.5-alpha"
PREVIOUS_VERSION = "0.6-alpha"
PATCH_PREVIOUS_VERSION = "0.6.1-alpha"
SOURCE_PREVIOUS_VERSION = "0.6.2-alpha"
GUIDANCE_PREVIOUS_VERSION = "0.6.3-alpha"
TUTORIAL_PREVIOUS_VERSION = "0.6.4-alpha"
READABILITY_PREVIOUS_VERSION = "0.6.4.1-alpha"
ARTIFACT_PREVIOUS_VERSION = "0.6.4.2-alpha"
NARRATIVE_PREVIOUS_VERSION = "0.6.4.3-alpha"
DIALOGUE_PREVIOUS_VERSION = "0.6.4.4-alpha"
COHESION_PREVIOUS_VERSION = "0.6.4.4.1-alpha"
MIGRATABLE_VERSIONS = {
    LEGACY_VERSION,
    PREVIOUS_VERSION,
    PATCH_PREVIOUS_VERSION,
    SOURCE_PREVIOUS_VERSION,
    GUIDANCE_PREVIOUS_VERSION,
    TUTORIAL_PREVIOUS_VERSION,
    READABILITY_PREVIOUS_VERSION,
    ARTIFACT_PREVIOUS_VERSION,
    NARRATIVE_PREVIOUS_VERSION,
    DIALOGUE_PREVIOUS_VERSION,
    COHESION_PREVIOUS_VERSION,
}
SOURCE_SYNC_POLICIES = {"tracked", "metadata_only", "local_only"}
SOURCE_GROUNDING_STATUSES = {"verified", "unverified", "needs_refresh", "conflicted"}
SOURCE_FRESHNESS_STATUSES = {"verified", "not_verified", "not_applicable"}
TEACHING_MODES = {"novice", "transfer", "fast"}
PREREQUISITE_DISTANCES = {"small", "medium", "large"}
TEACHING_SCOPE_KINDS = {"survey", "concept"}
GUIDANCE_STATUSES = {"not_started", "done", "not_applicable", "blocked"}
RUNTIME_VERIFICATION_STATUSES = {
    "not_started",
    "passed",
    "failed",
    "unavailable",
    "not_applicable",
}
TUTORIAL_QUALITY_STATUSES = {"incomplete", "complete"}
TUTORIAL_STRUCTURAL_STATUSES = {"incomplete", "passed"}
TUTORIAL_SELF_SUFFICIENCY_STATUSES = {"not_ready", "candidate"}
TUTORIAL_ISSUE_KINDS = {
    "tutorial_gap",
    "dialogue_teaching_gap",
    "note_relearning_gap",
    "resource_selection_gap",
}
HUMAN_VALIDATION_STATUSES = {"not_tested", "partial", "passed", "failed"}
HUMAN_VALIDATION_METHODS = {
    "user_confirmation",
    "note_only_relearn",
    "clean_session_relearn",
    "human_experiment",
}
TEACHING_DELIVERY_STATUSES = {"not_recorded", "delivered"}
UNDERSTANDING_EVIDENCE_STATUSES = {"unverified", "self_reported", "demonstrated"}
PRACTICE_EVIDENCE_STATUSES = {"none", "attempted", "verified"}
REVIEW_EVIDENCE_STATUSES = {"none", "attempted", "validated"}
INTERVALS = (1, 3, 7, 14, 30, 60)
MAX_DUE_BATCH = 7
MAX_OPTIMISTIC_RETRIES = 5
COMMIT_GUARD_TIMEOUT_SECONDS = 5.0
SLUG_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
HEADING_PATTERN = re.compile(r"^(#{1,6})[ \t]+(.+?)[ \t]*#*[ \t]*(?:\r?\n)?$")
FENCE_PATTERN = re.compile(r"^[ \t]*(`{3,}|~{3,})")
LEGACY_VALUE_FIELDS = {
    "project_value": "project",
    "interview_value": "interview",
    "dependency_value": "dependency",
}
APPEND_ONLY_ARRAYS = {
    "important_errors",
    "completed_deep_dives",
    "tutorial_issues",
}
KEYED_ARRAYS = {
    "topics": "id",
    "concepts": "id",
    "practice_records": "path",
    "review_records": "path",
}
SYSTEM_TIME_FIELDS = {
    "created_at",
    "updated_at",
    "answered_at",
    "completed_at",
    "started_at",
    "last_accessed_at",
    "last_practice",
    "last_review",
    "last_review_at",
    "checked_at",
    "last_verified_at",
    "practice_at",
    "reviewed_at",
    "recorded_at",
    "journal_updated_at",
    "migration_at",
    "date",
    "next_review_on",
}
TIME_TOKEN_KEY = "$learn_time"
MARKDOWN_TIME_TOKENS = {
    "$LEARN_ISO_NOW": "iso",
    "$LEARN_DATE": "date",
    "$LEARN_WEEK": "week",
    "$LEARN_COMPACT_TIME": "compact",
}


class LearnDataError(RuntimeError):
    """A user-actionable data or schema error."""


class RevisionConflict(LearnDataError):
    """The target changed after it was read."""


class MergeConflict(LearnDataError):
    """Two writers changed the same value and no safe merge exists."""


class _Missing:
    pass


MISSING = _Missing()


def real_now() -> datetime:
    return datetime.now().astimezone().replace(microsecond=0)


def iso_now(moment: datetime | None = None) -> str:
    return (moment or real_now()).isoformat(timespec="seconds")


def time_values(moment: datetime | None = None) -> dict[str, Any]:
    current = moment or real_now()
    iso_year, iso_week, _ = current.date().isocalendar()
    return {
        "iso": iso_now(current),
        "date": current.date().isoformat(),
        "tomorrow": (current.date() + timedelta(days=1)).isoformat(),
        "week_year": iso_year,
        "week": f"W{iso_week:02d}",
        "journal_path": f"journals/{iso_year}/W{iso_week:02d}.md",
        "compact": current.strftime("%Y-%m-%d-%H%M%S%z"),
    }


def emit(payload: dict[str, Any]) -> None:
    print(json.dumps(payload, ensure_ascii=False, indent=2))


def load_json(path: Path) -> Any:
    try:
        with path.open("r", encoding="utf-8-sig") as handle:
            return json.load(handle)
    except FileNotFoundError as exc:
        raise LearnDataError(f"Missing JSON file: {path}") from exc
    except json.JSONDecodeError as exc:
        raise LearnDataError(
            f"Invalid JSON in {path} at line {exc.lineno}, column {exc.colno}: {exc.msg}"
        ) from exc


def json_text(data: Any) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def sha256_bytes(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def file_revision(path: Path) -> str | None:
    try:
        return sha256_bytes(path.read_bytes())
    except FileNotFoundError:
        return None


def read_text_with_revision(path: Path) -> tuple[str, str | None]:
    try:
        payload = path.read_bytes()
    except FileNotFoundError:
        return "", None
    try:
        text = payload.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise LearnDataError(f"{path} must be UTF-8 text") from exc
    return text, sha256_bytes(payload)


def commit_guard_path(target: Path) -> Path:
    identity = sha256_bytes(str(target.resolve()).encode("utf-8"))
    guard_root = Path(tempfile.gettempdir()) / "learning-data-commit-guards"
    guard_root.mkdir(parents=True, exist_ok=True)
    return guard_root / f"{identity}.lock"


@contextmanager
def local_commit_guard(target: Path):
    """Serialize only the final revision-check/replace window on one machine."""
    lock_path = commit_guard_path(target)
    handle = lock_path.open("a+b")
    handle.seek(0, os.SEEK_END)
    if handle.tell() == 0:
        handle.write(b"\0")
        handle.flush()
    deadline = time.monotonic() + COMMIT_GUARD_TIMEOUT_SECONDS
    locked = False
    try:
        if os.name == "nt":
            import msvcrt

            while not locked:
                handle.seek(0)
                try:
                    msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
                    locked = True
                except OSError as exc:
                    if time.monotonic() >= deadline:
                        raise RevisionConflict(
                            f"Timed out waiting for local commit guard for {target}"
                        ) from exc
                    time.sleep(0.02)
        else:
            import fcntl

            while not locked:
                try:
                    fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                    locked = True
                except BlockingIOError as exc:
                    if time.monotonic() >= deadline:
                        raise RevisionConflict(
                            f"Timed out waiting for local commit guard for {target}"
                        ) from exc
                    time.sleep(0.02)
        yield
    finally:
        if locked:
            if os.name == "nt":
                import msvcrt

                handle.seek(0)
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                import fcntl

                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
        handle.close()


def write_text_atomic(
    path: Path,
    text: str,
    *,
    expected_revision: str | None | _Missing = MISSING,
) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temp_name = tempfile.mkstemp(
        dir=str(path.parent), prefix=f".{path.name}.", suffix=".tmp"
    )
    temp_path = Path(temp_name)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        with local_commit_guard(path):
            if expected_revision is not MISSING:
                actual_revision = file_revision(path)
                if actual_revision != expected_revision:
                    raise RevisionConflict(
                        f"Revision changed for {path}; expected {expected_revision}, "
                        f"found {actual_revision}. Re-read and merge before retrying."
                    )
            os.replace(temp_path, path)
            written_revision = file_revision(path)
            if written_revision is None:
                raise LearnDataError(f"Atomic write did not create {path}")
        return written_revision
    finally:
        if temp_path.exists():
            temp_path.unlink()


def write_json_atomic(
    path: Path,
    data: Any,
    *,
    expected_revision: str | None | _Missing = MISSING,
) -> str:
    revision = write_text_atomic(
        path,
        json_text(data),
        expected_revision=expected_revision,
    )
    load_json(path)
    return revision


def resolve_explicit_learn_root(raw_path: str) -> Path:
    candidate = Path(raw_path).expanduser().resolve()
    if candidate.is_dir() and candidate.name == ".learn":
        return candidate
    nested = candidate / ".learn"
    if nested.is_dir():
        return nested.resolve()
    raise LearnDataError(
        f"The explicit path is neither a .learn directory nor a directory containing one: {candidate}"
    )


def learning_home_config_path(environ: dict[str, str] | None = None) -> Path:
    """Return the platform-appropriate machine-local Learning Home config path."""
    env = os.environ if environ is None else environ
    override = env.get("LEARN_CONFIG_PATH")
    if override:
        return Path(override).expanduser().resolve()
    if os.name == "nt":
        base = env.get("APPDATA")
        root = Path(base).expanduser() if base else Path.home() / "AppData" / "Roaming"
        return (root / "learn" / "config.json").resolve()
    if sys.platform == "darwin":
        return (Path.home() / "Library" / "Application Support" / "learn" / "config.json").resolve()
    base = env.get("XDG_CONFIG_HOME")
    root = Path(base).expanduser() if base else Path.home() / ".config"
    return (root / "learn" / "config.json").resolve()


def configured_learn_root(environ: dict[str, str] | None = None) -> tuple[Path, str] | None:
    """Resolve LEARN_HOME or the small machine config without searching the disk."""
    env = os.environ if environ is None else environ
    raw_home = env.get("LEARN_HOME")
    if raw_home:
        return resolve_explicit_learn_root(raw_home), "environment:LEARN_HOME"

    config_path = learning_home_config_path(env)
    if not config_path.is_file():
        return None
    config = require_object(load_json(config_path), str(config_path))
    raw_configured = config.get("learn_home")
    if not isinstance(raw_configured, str) or not raw_configured.strip():
        raise LearnDataError(f"Machine config needs a non-empty learn_home: {config_path}")
    return resolve_explicit_learn_root(raw_configured), "machine-config"


def discover_learn_root(
    explicit: str | None, start: str | None, max_parent_levels: int
) -> tuple[Path, str]:
    if explicit:
        return resolve_explicit_learn_root(explicit), "explicit"

    cursor = Path(start or os.getcwd()).expanduser().resolve()
    if cursor.is_file():
        cursor = cursor.parent

    for depth in range(max_parent_levels + 1):
        candidate = cursor / ".learn"
        if candidate.is_dir():
            return candidate.resolve(), "current" if depth == 0 else f"parent:{depth}"
        parent = cursor.parent
        if parent == cursor:
            break
        cursor = parent

    configured = configured_learn_root()
    if configured is not None:
        return configured

    raise LearnDataError(
        "No .learn directory found by explicit path, local/parent search, LEARN_HOME, "
        "or machine config. Initialize one Personal Learning Home explicitly."
    )


def default_source_sync_policy(source: dict[str, Any]) -> str:
    """Choose the conservative portable default for one Source Registry record."""
    if isinstance(source.get("url"), str):
        return "metadata_only"
    source_type = source.get("type")
    authority = source.get("authority")
    relative_path = str(source.get("relative_path") or "").lower()
    if (
        authority == "user_provided"
        and source_type in {"markdown", "text", "code"}
        and not "/sources/materials/" in f"/{relative_path}"
    ):
        return "tracked"
    return "local_only"


def require_object(value: Any, label: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise LearnDataError(f"{label} must be a JSON object")
    return value


def require_list(value: Any, label: str) -> list[Any]:
    if not isinstance(value, list):
        raise LearnDataError(f"{label} must be a JSON array")
    return value


def parse_date(value: Any) -> date | None:
    if not isinstance(value, str) or not value.strip():
        return None
    text = value.strip()
    try:
        return date.fromisoformat(text[:10])
    except ValueError:
        return None


def parse_timestamp(value: Any) -> datetime | None:
    if not isinstance(value, str) or not value.strip():
        return None
    text = value.strip().replace("Z", "+00:00")
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError:
        return None
    return parsed if parsed.tzinfo is not None else None


def is_relative_safe_path(learn_root: Path, relative_path: Any) -> bool:
    if not isinstance(relative_path, str) or not relative_path.strip():
        return False
    rel = Path(relative_path.replace("/", os.sep))
    if rel.is_absolute():
        return False
    root = learn_root.resolve()
    resolved = (root / rel).resolve()
    try:
        resolved.relative_to(root)
    except ValueError:
        return False
    return True


def normalize_portable_path(value: Any, learn_root: Path) -> Any:
    """Convert known legacy .learn paths to paths relative to the data root."""
    if not isinstance(value, str) or not value.strip():
        return value
    text = value.strip().replace("\\", "/")
    while text.startswith("./"):
        text = text[2:]
    if text.startswith(".learn/"):
        return text[len(".learn/") :]

    # Absolute legacy paths can survive a copied .learn package. Retain only the
    # stable suffix after the .learn directory when that segment is explicit.
    parts = [part for part in text.split("/") if part]
    lowered = [part.lower() for part in parts]
    if ".learn" in lowered:
        position = len(lowered) - 1 - lowered[::-1].index(".learn")
        suffix = parts[position + 1 :]
        return "/".join(suffix) if suffix else value

    candidate = Path(value)
    if candidate.is_absolute():
        try:
            return candidate.resolve().relative_to(learn_root.resolve()).as_posix()
        except (OSError, ValueError):
            return value
    return text


def canonical_overview_path(slug: str) -> str:
    return f"topics/{slug}/OVERVIEW.md"


def canonical_learning_path(slug: str) -> str:
    return f"topics/{slug}/LEARNING_PATH.md"


def canonical_source_registry_path(slug: str) -> str:
    return f"topics/{slug}/sources/registry.json"


def empty_source_registry(slug: str, moment: datetime) -> dict[str, Any]:
    timestamp = iso_now(moment)
    return {
        "schema_version": SCHEMA_VERSION,
        "topic_id": slug,
        "created_at": timestamp,
        "updated_at": timestamp,
        "sources": [],
    }


def path_is_in_archive(value: Any) -> bool:
    if not isinstance(value, str) or not value.strip():
        return False
    normalized = value.replace("\\", "/")
    return any(part.lower() == "_archive" for part in normalized.split("/") if part)


def resolve_learn_relative(learn_root: Path, value: str, suffix: str | None = None) -> Path:
    if not is_relative_safe_path(learn_root, value):
        raise LearnDataError(f"Unsafe path outside .learn: {value!r}")
    target = learn_root / Path(value.replace("/", os.sep))
    if suffix is not None and target.suffix.lower() != suffix.lower():
        raise LearnDataError(f"Target must use the {suffix} suffix: {value!r}")
    return target


def canonical_json_identity(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def merge_path_label(path: tuple[str, ...]) -> str:
    return ".".join(path) if path else "<root>"


def keyed_array_map(
    values: list[Any], key_name: str, path: tuple[str, ...]
) -> tuple[list[str], dict[str, dict[str, Any]]]:
    order: list[str] = []
    mapped: dict[str, dict[str, Any]] = {}
    for position, value in enumerate(values):
        if not isinstance(value, dict):
            raise MergeConflict(
                f"{merge_path_label(path)}[{position}] must be an object for keyed merge"
            )
        key = value.get(key_name)
        if not isinstance(key, str) or not key:
            raise MergeConflict(
                f"{merge_path_label(path)}[{position}] needs non-empty {key_name!r}"
            )
        if key in mapped:
            raise MergeConflict(
                f"Duplicate {key_name} {key!r} in {merge_path_label(path)}"
            )
        order.append(key)
        mapped[key] = value
    return order, mapped


def merge_append_only_array(
    base: list[Any], current: list[Any], desired: list[Any], path: tuple[str, ...]
) -> list[Any]:
    base_ids = [canonical_json_identity(item) for item in base]
    current_ids = {canonical_json_identity(item) for item in current}
    desired_ids = {canonical_json_identity(item) for item in desired}
    missing_from_current = [item for item in base_ids if item not in current_ids]
    missing_from_desired = [item for item in base_ids if item not in desired_ids]
    if missing_from_current or missing_from_desired:
        raise MergeConflict(
            f"{merge_path_label(path)} is append-only; existing entries may not be removed "
            "or replaced"
        )

    result: list[Any] = []
    seen: set[str] = set()
    for source in (base, current, desired):
        for item in source:
            identity = canonical_json_identity(item)
            if identity not in seen:
                result.append(copy.deepcopy(item))
                seen.add(identity)
    return result


def merge_keyed_array(
    base: list[Any],
    current: list[Any],
    desired: list[Any],
    path: tuple[str, ...],
    key_name: str,
) -> list[Any]:
    base_order, base_map = keyed_array_map(base, key_name, path)
    current_order, current_map = keyed_array_map(current, key_name, path)
    desired_order, desired_map = keyed_array_map(desired, key_name, path)
    order = list(base_order)
    for key in current_order + desired_order:
        if key not in order:
            order.append(key)

    result: list[Any] = []
    for key in order:
        base_item = base_map.get(key, MISSING)
        current_item = current_map.get(key, base_item)
        desired_item = desired_map.get(key, MISSING)
        if desired_item is MISSING:
            desired_item = current_item if base_item is MISSING else base_item
        merged = merge_three_way(
            base_item,
            current_item,
            desired_item,
            path + (f"{key_name}={key}",),
        )
        if merged is not MISSING:
            result.append(merged)
    return result


def merge_generic_array(
    base: list[Any], current: list[Any], desired: list[Any], path: tuple[str, ...]
) -> list[Any]:
    if desired == base:
        return copy.deepcopy(current)
    if current == base:
        return copy.deepcopy(desired)
    if current == desired:
        return copy.deepcopy(current)
    if current[: len(base)] == base and desired[: len(base)] == base:
        result = copy.deepcopy(base)
        seen = {canonical_json_identity(item) for item in result}
        for source in (current[len(base) :], desired[len(base) :]):
            for item in source:
                identity = canonical_json_identity(item)
                if identity not in seen:
                    result.append(copy.deepcopy(item))
                    seen.add(identity)
        return result
    raise MergeConflict(
        f"Concurrent array edits conflict at {merge_path_label(path)}; re-read and "
        "apply a narrower structured update"
    )


def merge_three_way(
    base: Any,
    current: Any,
    desired: Any,
    path: tuple[str, ...] = (),
) -> Any:
    """Merge a candidate built from base onto current without silent overwrites."""
    if desired is MISSING:
        return copy.deepcopy(current) if current is not MISSING else MISSING
    if current is MISSING:
        if base is MISSING:
            return copy.deepcopy(desired)
        if desired == base:
            return MISSING
        raise MergeConflict(
            f"Value was deleted while being edited at {merge_path_label(path)}"
        )

    if isinstance(current, dict) and isinstance(desired, dict) and (
        base is MISSING or isinstance(base, dict)
    ):
        base_dict = {} if base is MISSING else base
        keys = list(base_dict)
        for key in list(current) + list(desired):
            if key not in keys:
                keys.append(key)
        merged_dict: dict[str, Any] = {}
        for key in keys:
            merged_value = merge_three_way(
                base_dict.get(key, MISSING),
                current.get(key, MISSING),
                desired.get(key, MISSING),
                path + (str(key),),
            )
            if merged_value is not MISSING:
                merged_dict[key] = merged_value
        return merged_dict

    if isinstance(current, list) and isinstance(desired, list) and (
        base is MISSING or isinstance(base, list)
    ):
        base_list = [] if base is MISSING else base
        field_name = path[-1] if path else ""
        if field_name in APPEND_ONLY_ARRAYS:
            return merge_append_only_array(base_list, current, desired, path)
        key_name = KEYED_ARRAYS.get(field_name)
        if key_name is not None:
            return merge_keyed_array(base_list, current, desired, path, key_name)
        return merge_generic_array(base_list, current, desired, path)

    if desired == base:
        return copy.deepcopy(current)
    if current == base or current == desired:
        return copy.deepcopy(desired)
    if base is MISSING and current == desired:
        return copy.deepcopy(current)
    raise MergeConflict(
        f"Concurrent edits changed the same value at {merge_path_label(path)}"
    )


def is_time_token(value: Any) -> bool:
    return isinstance(value, dict) and TIME_TOKEN_KEY in value


def validate_time_token(value: dict[str, Any], path: tuple[str, ...]) -> None:
    allowed_keys = {TIME_TOKEN_KEY, "offset_days"}
    if set(value) - allowed_keys:
        raise LearnDataError(
            f"Invalid system-time token at {merge_path_label(path)}"
        )
    if value.get(TIME_TOKEN_KEY) not in {"iso", "date", "week", "compact"}:
        raise LearnDataError(
            f"Unknown system-time token at {merge_path_label(path)}"
        )
    offset = value.get("offset_days", 0)
    if not isinstance(offset, int) or abs(offset) > 3660:
        raise LearnDataError(
            f"offset_days at {merge_path_label(path)} must be an integer within 3660 days"
        )


def validate_system_time_changes(
    base: Any, candidate: Any, path: tuple[str, ...] = ()
) -> None:
    if is_time_token(candidate):
        validate_time_token(candidate, path)
        return
    if isinstance(candidate, dict):
        base_dict = base if isinstance(base, dict) else {}
        for key, value in candidate.items():
            base_value = base_dict.get(key, MISSING)
            if (
                key in SYSTEM_TIME_FIELDS
                and value is not None
                and value != base_value
                and not is_time_token(value)
            ):
                raise LearnDataError(
                    f"System-owned time {merge_path_label(path + (key,))} must use "
                    f'{{"{TIME_TOKEN_KEY}": "iso"}} or a date token; literal or '
                    "prompt-supplied times are rejected"
                )
            validate_system_time_changes(base_value, value, path + (str(key),))
    elif isinstance(candidate, list):
        base_list = base if isinstance(base, list) else []
        field_name = path[-1] if path else ""
        key_name = KEYED_ARRAYS.get(field_name)
        base_by_key: dict[str, Any] = {}
        if key_name is not None:
            for item in base_list:
                if isinstance(item, dict) and isinstance(item.get(key_name), str):
                    base_by_key[item[key_name]] = item
        for position, value in enumerate(candidate):
            if (
                key_name is not None
                and isinstance(value, dict)
                and isinstance(value.get(key_name), str)
            ):
                base_value = base_by_key.get(value[key_name], MISSING)
            else:
                base_value = base_list[position] if position < len(base_list) else MISSING
            validate_system_time_changes(
                base_value, value, path + (str(position),)
            )


def resolve_time_tokens(value: Any, moment: datetime) -> Any:
    if is_time_token(value):
        validate_time_token(value, ())
        shifted = moment + timedelta(days=value.get("offset_days", 0))
        kind = value[TIME_TOKEN_KEY]
        if kind == "iso":
            return iso_now(shifted)
        if kind == "date":
            return shifted.date().isoformat()
        if kind == "week":
            iso_year, iso_week, _ = shifted.date().isocalendar()
            return f"{iso_year}-W{iso_week:02d}"
        return shifted.strftime("%Y-%m-%d-%H%M%S%z")
    if isinstance(value, dict):
        return {key: resolve_time_tokens(item, moment) for key, item in value.items()}
    if isinstance(value, list):
        return [resolve_time_tokens(item, moment) for item in value]
    return copy.deepcopy(value)


def markdown_body_hash(body: str) -> str:
    return sha256_bytes(body.encode("utf-8"))


def normalize_heading_title(raw: str) -> str:
    return re.sub(r"[ \t]+#+[ \t]*$", "", raw).strip()


def parse_markdown_sections(text: str) -> tuple[str | None, list[dict[str, Any]]]:
    lines = text.splitlines(keepends=True)
    offsets: list[int] = []
    cursor = 0
    for line in lines:
        offsets.append(cursor)
        cursor += len(line)

    headings: list[dict[str, Any]] = []
    fence_character: str | None = None
    fence_length = 0
    document_title: str | None = None
    stack: list[dict[str, Any]] = []
    for position, line in enumerate(lines):
        fence = FENCE_PATTERN.match(line)
        if fence:
            marker = fence.group(1)
            if fence_character is None:
                fence_character = marker[0]
                fence_length = len(marker)
            elif marker[0] == fence_character and len(marker) >= fence_length:
                fence_character = None
                fence_length = 0
            continue
        if fence_character is not None:
            continue
        match = HEADING_PATTERN.match(line)
        if not match:
            continue
        level = len(match.group(1))
        title = normalize_heading_title(match.group(2))
        start = offsets[position]
        heading_end = start + len(line)
        if document_title is None and level == 1:
            document_title = title
            stack = []
            continue
        while stack and stack[-1]["level"] >= level:
            stack.pop()
        path = tuple(
            [(item["level"], item["title"]) for item in stack]
            + [(level, title)]
        )
        record = {
            "level": level,
            "title": title,
            "start": start,
            "heading_end": heading_end,
            "path": path,
        }
        headings.append(record)
        stack.append(record)

    for index, heading in enumerate(headings):
        direct_end = headings[index + 1]["start"] if index + 1 < len(headings) else len(text)
        subtree_end = len(text)
        has_children = False
        for later in headings[index + 1 :]:
            if later["level"] > heading["level"]:
                has_children = True
                continue
            subtree_end = later["start"]
            break
        heading["body_start"] = heading["heading_end"]
        heading["direct_end"] = direct_end
        heading["subtree_end"] = subtree_end
        heading["has_children"] = has_children
        heading["body"] = text[heading["body_start"] : direct_end]
    return document_title, headings


def normalize_markdown_path(raw_path: Any) -> tuple[tuple[int, str], ...]:
    if not isinstance(raw_path, list) or not raw_path:
        raise LearnDataError("Markdown section path must be a non-empty array")
    normalized: list[tuple[int, str]] = []
    previous_level = 0
    for position, raw_part in enumerate(raw_path):
        if not isinstance(raw_part, dict):
            raise LearnDataError(f"Markdown path[{position}] must be an object")
        level = raw_part.get("level")
        title = raw_part.get("title")
        if not isinstance(level, int) or level < 1 or level > 6:
            raise LearnDataError(f"Markdown path[{position}].level must be 1..6")
        if not isinstance(title, str) or not title.strip():
            raise LearnDataError(f"Markdown path[{position}].title must be non-empty")
        if normalized and level <= previous_level:
            raise LearnDataError("Markdown child heading levels must increase")
        normalized.append((level, title.strip()))
        previous_level = level
    return tuple(normalized)


def markdown_path_payload(path: tuple[tuple[int, str], ...]) -> list[dict[str, Any]]:
    return [{"level": level, "title": title} for level, title in path]


def markdown_path_label(path: tuple[tuple[int, str], ...]) -> str:
    return " > ".join(f"{'#' * level} {title}" for level, title in path)


def normalized_markdown_body(content: str) -> str:
    content = content.replace("\r\n", "\n").replace("\r", "\n").strip("\n")
    if not content:
        return "\n"
    return f"\n{content}\n\n"


def replace_markdown_time_tokens(content: str, moment: datetime) -> str:
    values = time_values(moment)
    replacements = {
        "$LEARN_ISO_NOW": str(values["iso"]),
        "$LEARN_DATE": str(values["date"]),
        "$LEARN_WEEK": f"{values['week_year']} {values['week']}",
        "$LEARN_COMPACT_TIME": str(values["compact"]),
    }
    result = content
    for token in MARKDOWN_TIME_TOKENS:
        result = result.replace(token, replacements[token])
    return result


def find_markdown_section(
    sections: list[dict[str, Any]], path: tuple[tuple[int, str], ...]
) -> dict[str, Any] | None:
    matches = [section for section in sections if section["path"] == path]
    if len(matches) > 1:
        raise MergeConflict(f"Duplicate Markdown section path: {markdown_path_label(path)}")
    return matches[0] if matches else None


def insert_markdown_section(
    text: str,
    path: tuple[tuple[int, str], ...],
    body: str,
) -> str:
    _, sections = parse_markdown_sections(text)
    prefix_length = 0
    parent: dict[str, Any] | None = None
    for length in range(len(path), 0, -1):
        candidate = find_markdown_section(sections, path[:length])
        if candidate is not None:
            prefix_length = length
            parent = candidate
            break
    if prefix_length == len(path):
        raise MergeConflict(f"Section already exists: {markdown_path_label(path)}")

    insertion_point = parent["subtree_end"] if parent is not None else len(text)
    block_parts: list[str] = []
    for index, (level, title) in enumerate(path[prefix_length:]):
        block_parts.append(f"{'#' * level} {title}\n")
        if index < len(path[prefix_length:]) - 1:
            block_parts.append("\n")
    block_parts.append(body)
    block = "".join(block_parts)
    prefix = text[:insertion_point]
    suffix = text[insertion_point:]
    if prefix and not prefix.endswith("\n\n"):
        prefix = prefix.rstrip("\n") + "\n\n"
    if suffix and not block.endswith("\n\n"):
        block = block.rstrip("\n") + "\n\n"
    return prefix + block + suffix


def apply_markdown_updates(
    current_text: str,
    spec: dict[str, Any],
    moment: datetime,
) -> tuple[str, list[str]]:
    document_title, _ = parse_markdown_sections(current_text)
    if not current_text:
        requested_title = spec.get("document_title")
        if not isinstance(requested_title, str) or not requested_title.strip():
            raise LearnDataError("document_title is required when creating Markdown")
        current_text = f"# {requested_title.strip()}\n"
        document_title = requested_title.strip()
    elif document_title is None:
        raise LearnDataError("Existing Markdown must have one document H1 title")

    raw_updates = require_list(spec.get("sections"), "merge-markdown.sections")
    if not raw_updates and current_text == f"# {document_title}\n":
        raise LearnDataError("Refusing to create a Markdown file with only an empty title")
    changed_paths: list[str] = []
    text = current_text
    for position, raw_update in enumerate(raw_updates):
        update = require_object(raw_update, f"merge-markdown.sections[{position}]")
        path = normalize_markdown_path(update.get("path"))
        mode = update.get("mode", "replace")
        if mode not in {"replace", "append_unique", "remove"}:
            raise LearnDataError(
                f"Unsupported Markdown merge mode {mode!r} at {markdown_path_label(path)}"
            )
        _, sections = parse_markdown_sections(text)
        section = find_markdown_section(sections, path)
        expected_present = "expected_sha256" in update
        expected_hash = update.get("expected_sha256")

        if mode == "append_unique":
            content = update.get("content")
            if not isinstance(content, str) or not content.strip():
                raise LearnDataError(
                    f"append_unique needs non-empty content at {markdown_path_label(path)}"
                )
            content = replace_markdown_time_tokens(content, moment).strip("\n")
            if section is None:
                text = insert_markdown_section(text, path, normalized_markdown_body(content))
                changed_paths.append(markdown_path_label(path))
                continue
            if content in section["body"]:
                continue
            existing = section["body"].strip("\n")
            combined = f"{existing}\n\n{content}" if existing else content
            replacement = normalized_markdown_body(combined)
            text = (
                text[: section["body_start"]]
                + replacement
                + text[section["direct_end"] :]
            )
            changed_paths.append(markdown_path_label(path))
            continue

        if not expected_present:
            raise LearnDataError(
                f"{mode} requires expected_sha256 at {markdown_path_label(path)}"
            )
        if section is None:
            if mode == "remove":
                if expected_hash is None:
                    continue
                raise MergeConflict(
                    f"Section disappeared before remove: {markdown_path_label(path)}"
                )
            if expected_hash is not None:
                raise MergeConflict(
                    f"Section disappeared before replace: {markdown_path_label(path)}"
                )
            content = update.get("content")
            if not isinstance(content, str) or not content.strip():
                raise LearnDataError(
                    f"New section needs real content at {markdown_path_label(path)}"
                )
            content = replace_markdown_time_tokens(content, moment)
            text = insert_markdown_section(text, path, normalized_markdown_body(content))
            changed_paths.append(markdown_path_label(path))
            continue

        actual_hash = markdown_body_hash(section["body"])
        content = update.get("content", "")
        if mode == "replace" and isinstance(content, str):
            content = replace_markdown_time_tokens(content, moment)
            desired_body = normalized_markdown_body(content)
            if actual_hash != expected_hash:
                if section["body"].strip() == desired_body.strip():
                    continue
                raise MergeConflict(
                    f"Target section changed concurrently: {markdown_path_label(path)}"
                )
            if not content.strip():
                raise LearnDataError(
                    f"Empty replacement is not allowed at {markdown_path_label(path)}; "
                    "use remove only for a verified relocation"
                )
            if section["body"] == desired_body:
                continue
            text = (
                text[: section["body_start"]]
                + desired_body
                + text[section["direct_end"] :]
            )
            changed_paths.append(markdown_path_label(path))
            continue

        if mode == "remove":
            if actual_hash != expected_hash:
                raise MergeConflict(
                    f"Target section changed concurrently: {markdown_path_label(path)}"
                )
            if section["has_children"]:
                raise MergeConflict(
                    f"Refusing to remove section with child headings: {markdown_path_label(path)}"
                )
            text = text[: section["start"]] + text[section["subtree_end"] :]
            changed_paths.append(markdown_path_label(path))
            continue

        raise LearnDataError(
            f"replace needs string content at {markdown_path_label(path)}"
        )
    return text, changed_paths


def topic_state_paths(learn_root: Path) -> list[Path]:
    topics_root = learn_root / "topics"
    if not topics_root.exists():
        return []
    return sorted(
        (path for path in topics_root.glob("*/state.json") if path.is_file()),
        key=lambda item: item.parent.name,
    )


def concept_review_eligible(concept: dict[str, Any]) -> bool:
    priority = concept.get("priority")
    exposure = concept.get("exposure")
    status = concept.get("learning_status")
    if priority in {"low", "defer"} or exposure == "unseen" or status in {"unseen", "deferred"}:
        return False
    selected = concept.get("selected_depth") not in {None, "none"}
    has_error = bool(concept.get("important_errors"))
    has_learning_evidence = status in {"working", "weak", "strong"}
    is_seen_high = priority == "high" and exposure == "seen"
    return selected or has_error or has_learning_evidence or is_seen_high


def migrate_concept(concept: dict[str, Any], migration_day: date) -> None:
    signals_value = concept.get("value_signals")
    if signals_value is None:
        signals: dict[str, Any] = {}
        concept["value_signals"] = signals
    elif isinstance(signals_value, dict):
        signals = signals_value
    else:
        raise LearnDataError(
            f"Concept {concept.get('id', '<unknown>')} has non-object value_signals"
        )

    for legacy_field, signal_name in LEGACY_VALUE_FIELDS.items():
        if legacy_field in concept and concept[legacy_field] is not None:
            signals.setdefault(signal_name, concept[legacy_field])

    errors = concept.setdefault("important_errors", [])
    require_list(errors, f"concept[{concept.get('id', '<unknown>')}].important_errors")
    concept.setdefault("note_path", None)

    if "review_schedule" not in concept:
        if concept_review_eligible(concept):
            last_review = concept.get("last_review")
            last_review_day = parse_date(last_review)
            base_day = last_review_day or migration_day
            concept["review_schedule"] = {
                "eligible": True,
                "last_review_at": last_review,
                "next_review_on": (base_day + timedelta(days=1)).isoformat(),
                "interval_days": 1,
                "last_result": None,
            }
        else:
            concept["review_schedule"] = None


def add_unverified_source_grounding(concept: dict[str, Any]) -> None:
    concept.setdefault(
        "source_grounding",
        {
            "status": "unverified",
            "source_ids": [],
            "last_verified_at": None,
        },
    )


def migrate_state(
    original: dict[str, Any], state_path: Path, migration_moment: datetime
) -> tuple[dict[str, Any], bool]:
    version = original.get("schema_version")
    if version == SCHEMA_VERSION:
        return copy.deepcopy(original), False
    if version not in MIGRATABLE_VERSIONS:
        raise LearnDataError(
            f"Unsupported schema_version {version!r} in {state_path}; expected one of "
            f"{sorted(MIGRATABLE_VERSIONS | {SCHEMA_VERSION})}"
        )

    state = copy.deepcopy(original)
    slug = state.get("slug")
    topic = state.get("topic")
    if not isinstance(slug, str) or not SLUG_PATTERN.fullmatch(slug):
        raise LearnDataError(f"Invalid or missing slug in {state_path}: {slug!r}")
    if not isinstance(topic, str) or not topic.strip():
        raise LearnDataError(f"Invalid or missing topic in {state_path}")

    learn_root = state_path.parent.parent.parent
    concepts = require_list(state.get("concepts", []), f"{state_path}.concepts")
    for position, raw_concept in enumerate(concepts):
        concept = require_object(raw_concept, f"{state_path}.concepts[{position}]")
        if version == LEGACY_VERSION:
            migrate_concept(concept, migration_moment.date())
        add_unverified_source_grounding(concept)
        if concept.get("note_path") is not None:
            concept["note_path"] = normalize_portable_path(
                concept.get("note_path"), learn_root
            )

    target = state.get("target")
    if (
        version == LEGACY_VERSION
        and isinstance(target, dict)
        and "context" not in target
        and "project_context" in target
    ):
        target["context"] = target.get("project_context")

    survey = state.get("survey")
    if isinstance(survey, dict) and "prototype_path" in survey:
        survey["prototype_path"] = normalize_portable_path(
            survey.get("prototype_path"), learn_root
        )
    if isinstance(survey, dict):
        verification = survey.get("source_verification")
        if isinstance(verification, dict):
            verification.setdefault("source_ids", [])
            verification.setdefault(
                "freshness",
                "not_applicable"
                if verification.get("status") == "not_applicable"
                else "not_verified",
            )
    for record_field in ("practice_records", "review_records"):
        records = state.get(record_field)
        if isinstance(records, list):
            for record in records:
                if isinstance(record, dict) and "path" in record:
                    record["path"] = normalize_portable_path(record.get("path"), learn_root)

    state["schema_version"] = SCHEMA_VERSION
    if version == LEGACY_VERSION:
        state.setdefault("category", "other")
        state.setdefault("pending_review", None)
        state.setdefault("deferred_topics", [])
        state.setdefault("completed_deep_dives", [])
        state.setdefault("weak_areas", [])
        state.setdefault("practice_records", [])
        state.setdefault("review_records", [])

    overview_relative = canonical_overview_path(slug)
    overview_file = learn_root / Path(overview_relative.replace("/", os.sep))
    state["overview_path"] = overview_relative if overview_file.is_file() else None
    if "learning_path_path" not in state:
        state["learning_path_path"] = None
    elif state.get("learning_path_path") is not None:
        state["learning_path_path"] = normalize_portable_path(
            state.get("learning_path_path"), learn_root
        )
    state.setdefault("teaching_strategy", None)
    state["updated_at"] = iso_now(migration_moment)
    return state, True


def index_topic_lookup(index: dict[str, Any] | None) -> dict[str, dict[str, Any]]:
    if index is None:
        return {}
    entries = require_list(index.get("topics", []), "index.topics")
    lookup: dict[str, dict[str, Any]] = {}
    for position, raw_entry in enumerate(entries):
        entry = require_object(raw_entry, f"index.topics[{position}]")
        topic_id = entry.get("id")
        if not isinstance(topic_id, str) or not topic_id:
            raise LearnDataError(f"index.topics[{position}].id must be a non-empty string")
        if topic_id in lookup:
            raise LearnDataError(f"Duplicate Topic id in index: {topic_id}")
        lookup[topic_id] = copy.deepcopy(entry)
    return lookup


def choose_latest_topic(states: list[tuple[Path, dict[str, Any]]]) -> str | None:
    if not states:
        return None

    def sort_key(item: tuple[Path, dict[str, Any]]) -> tuple[float, str]:
        path, state = item
        updated = parse_timestamp(state.get("updated_at"))
        return (updated.timestamp() if updated is not None else float("-inf"), path.parent.name)

    return max(states, key=sort_key)[1].get("slug")


def build_index(
    existing: dict[str, Any] | None,
    states: list[tuple[Path, dict[str, Any]]],
    moment: datetime,
    activate: str | None = None,
) -> dict[str, Any]:
    if existing is not None:
        version = existing.get("schema_version")
        if version not in {None, *MIGRATABLE_VERSIONS, SCHEMA_VERSION}:
            raise LearnDataError(f"Unsupported index schema_version: {version!r}")
        index = copy.deepcopy(existing)
    else:
        index = {}

    previous_entries = index_topic_lookup(existing)
    state_ids = {state.get("slug") for _, state in states}
    requested_active = activate or index.get("active_topic")
    if requested_active not in state_ids:
        if activate:
            raise LearnDataError(f"Cannot activate missing Topic state: {activate}")
        requested_active = choose_latest_topic(states)

    entries: list[dict[str, Any]] = []
    seen: set[str] = set()
    for state_path, state in sorted(states, key=lambda item: str(item[0])):
        slug = state.get("slug")
        topic = state.get("topic")
        if not isinstance(slug, str) or not SLUG_PATTERN.fullmatch(slug):
            raise LearnDataError(f"Invalid Topic slug in {state_path}: {slug!r}")
        if not isinstance(topic, str) or not topic.strip():
            raise LearnDataError(f"Missing Topic name in {state_path}")
        if slug in seen:
            raise LearnDataError(f"Duplicate Topic slug across state files: {slug}")
        seen.add(slug)

        entry = previous_entries.get(slug, {})
        old_status = entry.get("status")
        if slug == requested_active:
            status = "active"
        elif old_status in {"completed", "archived"}:
            status = old_status
        else:
            status = "paused"

        state_created = state.get("created_at")
        state_updated = state.get("updated_at")
        entry.update(
            {
                "id": slug,
                "name": topic,
                "category": state.get("category") or entry.get("category") or "other",
                "status": status,
                "created_at": state_created or entry.get("created_at") or iso_now(moment),
                "updated_at": state_updated or entry.get("updated_at") or iso_now(moment),
                "relative_path": f"topics/{slug}",
            }
        )
        if activate == slug:
            entry["last_accessed_at"] = iso_now(moment)
        else:
            entry.setdefault("last_accessed_at", entry["updated_at"])
        entries.append(entry)

    # Preserve unknown/dangling entries rather than deleting potential user data.
    for topic_id, entry in sorted(previous_entries.items()):
        if topic_id not in seen:
            preserved = copy.deepcopy(entry)
            if preserved.get("status") == "active":
                preserved["status"] = "paused"
            entries.append(preserved)

    index.setdefault("created_at", iso_now(moment))
    index["schema_version"] = SCHEMA_VERSION
    index["active_topic"] = requested_active
    index["topics"] = entries
    return index


def material_without_updated_at(data: dict[str, Any]) -> dict[str, Any]:
    cloned = copy.deepcopy(data)
    cloned.pop("updated_at", None)
    return cloned


def finalize_index_timestamp(
    original: dict[str, Any] | None, candidate: dict[str, Any], moment: datetime
) -> tuple[dict[str, Any], bool]:
    if original is not None and material_without_updated_at(original) == material_without_updated_at(candidate):
        candidate["updated_at"] = original.get("updated_at")
        return candidate, candidate != original
    candidate["updated_at"] = iso_now(moment)
    return candidate, original != candidate


def unique_backup_dir(learn_root: Path, moment: datetime) -> Path:
    stem = f"migration-to-0.6.5-{moment.strftime('%Y%m%d-%H%M%S%z')}"
    candidate = learn_root / "backups" / stem
    counter = 2
    while candidate.exists():
        candidate = learn_root / "backups" / f"{stem}-{counter}"
        counter += 1
    return candidate


def legacy_topic_journal_paths(learn_root: Path) -> list[Path]:
    topics_root = learn_root / "topics"
    if not topics_root.is_dir():
        return []
    found: list[Path] = []
    for topic_dir in sorted(path for path in topics_root.iterdir() if path.is_dir()):
        for candidate in sorted(path for path in topic_dir.iterdir() if path.is_file()):
            upper_name = candidate.name.upper()
            if upper_name == "STUDY-LOG.MD" or (
                upper_name.startswith("WEEKLY-") and upper_name.endswith(".MD")
            ):
                found.append(candidate)
    return found


def legacy_journal_destination(learn_root: Path, source: Path) -> Path:
    topic_id = source.parent.name
    destination_root = learn_root / "journals" / "legacy" / topic_id
    candidate = destination_root / source.name
    if not candidate.exists():
        return candidate
    digest = file_revision(source) or "unknown"
    candidate = destination_root / f"{source.stem}-from-topic-root-{digest[:8]}{source.suffix}"
    counter = 2
    while candidate.exists():
        candidate = destination_root / (
            f"{source.stem}-from-topic-root-{digest[:8]}-{counter}{source.suffix}"
        )
        counter += 1
    return candidate


def create_backup(
    learn_root: Path,
    state_paths: list[Path],
    include_index: bool,
    moment: datetime,
    from_schemas: set[str],
    extra_paths: list[Path] | None = None,
) -> Path:
    backup_root = unique_backup_dir(learn_root, moment)
    copied: list[str] = []
    sources = list(state_paths)
    for extra_path in extra_paths or []:
        if extra_path not in sources:
            sources.append(extra_path)
    for source_path in sources:
        relative = source_path.relative_to(learn_root)
        destination = backup_root / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source_path, destination)
        copied.append(relative.as_posix())
    index_path = learn_root / "index.json"
    if include_index and index_path.exists():
        destination = backup_root / "index.json"
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(index_path, destination)
        copied.append("index.json")
    manifest = {
        "created_at": iso_now(moment),
        "from_schemas": sorted(from_schemas),
        "to_schema": SCHEMA_VERSION,
        "files": copied,
    }
    write_json_atomic(backup_root / "manifest.json", manifest)
    return backup_root


def load_states(learn_root: Path) -> list[tuple[Path, dict[str, Any]]]:
    loaded: list[tuple[Path, dict[str, Any]]] = []
    for path in topic_state_paths(learn_root):
        loaded.append((path, require_object(load_json(path), str(path))))
    return loaded


def command_discover(args: argparse.Namespace) -> int:
    learn_root, method = discover_learn_root(
        args.learn_root, args.start, args.max_parent_levels
    )
    emit({"learn_root": str(learn_root), "discovery": method})
    return 0


def command_time(args: argparse.Namespace) -> int:
    emit(time_values())
    return 0


def command_revision(args: argparse.Namespace) -> int:
    learn_root, method = discover_learn_root(
        args.learn_root, args.start, args.max_parent_levels
    )
    target = resolve_learn_relative(learn_root, args.path)
    revision = file_revision(target)
    emit(
        {
            "learn_root": str(learn_root),
            "discovery": method,
            "path": args.path.replace("\\", "/"),
            "exists": revision is not None,
            "sha256": revision,
            "size": target.stat().st_size if target.exists() else 0,
        }
    )
    return 0


def command_commit_json(args: argparse.Namespace) -> int:
    learn_root, method = discover_learn_root(
        args.learn_root, args.start, args.max_parent_levels
    )
    target = resolve_learn_relative(learn_root, args.path, ".json")
    base = require_object(load_json(Path(args.base_file)), args.base_file)
    raw_candidate = require_object(load_json(Path(args.candidate_file)), args.candidate_file)
    validate_system_time_changes(base, raw_candidate)
    moment = real_now()
    desired = require_object(resolve_time_tokens(raw_candidate, moment), "candidate")
    concurrent_merge = False

    for attempt in range(1, MAX_OPTIMISTIC_RETRIES + 1):
        current_text, revision = read_text_with_revision(target)
        if revision is None:
            if not args.create:
                raise LearnDataError(
                    f"JSON target does not exist: {target}; use --create only for intentional creation"
                )
            current: dict[str, Any] = {}
        else:
            try:
                current = require_object(json.loads(current_text), str(target))
            except json.JSONDecodeError as exc:
                raise LearnDataError(
                    f"Invalid JSON in {target} at line {exc.lineno}, column {exc.colno}: {exc.msg}"
                ) from exc
        concurrent_merge = concurrent_merge or current != base
        merged = require_object(merge_three_way(base, current, desired), "merged JSON")

        before_material = material_without_updated_at(current)
        after_material = material_without_updated_at(merged)
        if before_material == after_material:
            emit(
                {
                    "changed": False,
                    "learn_root": str(learn_root),
                    "discovery": method,
                    "path": args.path.replace("\\", "/"),
                    "sha256": revision,
                    "concurrent_merge": concurrent_merge,
                    "attempts": attempt,
                }
            )
            return 0
        if revision is None and "created_at" not in merged:
            merged["created_at"] = iso_now(moment)
        merged["updated_at"] = iso_now(moment)
        try:
            written_revision = write_json_atomic(
                target, merged, expected_revision=revision
            )
        except RevisionConflict:
            if attempt == MAX_OPTIMISTIC_RETRIES:
                raise RevisionConflict(
                    f"{target} kept changing during {MAX_OPTIMISTIC_RETRIES} optimistic retries"
                )
            continue
        emit(
            {
                "changed": True,
                "learn_root": str(learn_root),
                "discovery": method,
                "path": args.path.replace("\\", "/"),
                "sha256": written_revision,
                "concurrent_merge": concurrent_merge,
                "attempts": attempt,
                "updated_at": merged["updated_at"],
            }
        )
        return 0
    raise RevisionConflict(f"Unable to commit {target}")


def command_inspect_markdown(args: argparse.Namespace) -> int:
    learn_root, method = discover_learn_root(
        args.learn_root, args.start, args.max_parent_levels
    )
    target = resolve_learn_relative(learn_root, args.path, ".md")
    text, revision = read_text_with_revision(target)
    document_title, sections = parse_markdown_sections(text)
    emit(
        {
            "learn_root": str(learn_root),
            "discovery": method,
            "path": args.path.replace("\\", "/"),
            "exists": revision is not None,
            "sha256": revision,
            "document_title": document_title,
            "sections": [
                {
                    "path": markdown_path_payload(section["path"]),
                    "body_sha256": markdown_body_hash(section["body"]),
                    "has_children": section["has_children"],
                }
                for section in sections
            ],
        }
    )
    return 0


def command_merge_markdown(args: argparse.Namespace) -> int:
    learn_root, method = discover_learn_root(
        args.learn_root, args.start, args.max_parent_levels
    )
    target = resolve_learn_relative(learn_root, args.path, ".md")
    spec = require_object(load_json(Path(args.updates_file)), args.updates_file)
    moment = real_now()
    retried = False

    for attempt in range(1, MAX_OPTIMISTIC_RETRIES + 1):
        current_text, revision = read_text_with_revision(target)
        merged_text, changed_sections = apply_markdown_updates(
            current_text, spec, moment
        )
        if merged_text == current_text:
            emit(
                {
                    "changed": False,
                    "learn_root": str(learn_root),
                    "discovery": method,
                    "path": args.path.replace("\\", "/"),
                    "sha256": revision,
                    "concurrent_rebase": retried,
                    "attempts": attempt,
                    "sections": [],
                }
            )
            return 0
        try:
            written_revision = write_text_atomic(
                target,
                merged_text,
                expected_revision=revision,
            )
        except RevisionConflict:
            retried = True
            if attempt == MAX_OPTIMISTIC_RETRIES:
                raise RevisionConflict(
                    f"{target} kept changing during {MAX_OPTIMISTIC_RETRIES} optimistic retries"
                )
            continue
        parse_markdown_sections(target.read_text(encoding="utf-8-sig"))
        emit(
            {
                "changed": True,
                "learn_root": str(learn_root),
                "discovery": method,
                "path": args.path.replace("\\", "/"),
                "sha256": written_revision,
                "concurrent_rebase": retried,
                "attempts": attempt,
                "sections": changed_sections,
                "updated_at": iso_now(moment),
            }
        )
        return 0
    raise RevisionConflict(f"Unable to merge {target}")


def command_migrate(args: argparse.Namespace) -> int:
    learn_root, method = discover_learn_root(
        args.learn_root, args.start, args.max_parent_levels
    )
    moment = real_now()
    originals = load_states(learn_root)
    original_revisions = {path: file_revision(path) for path, _ in originals}
    migrated: list[tuple[Path, dict[str, Any]]] = []
    changed_state_paths: list[Path] = []
    for state_path, state in originals:
        candidate, changed = migrate_state(state, state_path, moment)
        migrated.append((state_path, candidate))
        if changed:
            changed_state_paths.append(state_path)

    index_path = learn_root / "index.json"
    index_revision = file_revision(index_path)
    existing_index = (
        require_object(load_json(index_path), str(index_path)) if index_path.exists() else None
    )
    candidate_index = build_index(existing_index, migrated, moment)
    candidate_index, index_changed = finalize_index_timestamp(
        existing_index, candidate_index, moment
    )
    legacy_journals = legacy_topic_journal_paths(learn_root)
    legacy_revisions = {path: file_revision(path) for path in legacy_journals}
    legacy_moves = [
        (path, legacy_journal_destination(learn_root, path))
        for path in legacy_journals
    ]
    missing_registries: list[tuple[Path, str]] = []
    source_artifacts: list[
        tuple[Path, dict[str, Any], dict[str, Any], str | None, str]
    ] = []
    for state_path, state in migrated:
        topic_id = str(state.get("slug"))
        registry_path = learn_root / Path(
            canonical_source_registry_path(topic_id).replace("/", os.sep)
        )
        if not registry_path.exists():
            missing_registries.append((registry_path, topic_id))
        else:
            registry = require_object(load_json(registry_path), str(registry_path))
            registry_version = registry.get("schema_version")
            if registry_version != SCHEMA_VERSION:
                if registry_version not in MIGRATABLE_VERSIONS:
                    raise LearnDataError(
                        f"Unsupported Source Registry schema_version {registry_version!r} "
                        f"in {registry_path}"
                    )
                candidate_registry = copy.deepcopy(registry)
                candidate_registry["schema_version"] = SCHEMA_VERSION
                for raw_source in candidate_registry.get("sources", []):
                    if isinstance(raw_source, dict):
                        raw_source.setdefault(
                            "sync_policy", default_source_sync_policy(raw_source)
                        )
                source_artifacts.append(
                    (
                        registry_path,
                        registry,
                        candidate_registry,
                        file_revision(registry_path),
                        "registry",
                    )
                )
        source_index_path = state_path.parent / "sources" / "index.json"
        if source_index_path.is_file():
            source_index = require_object(
                load_json(source_index_path), str(source_index_path)
            )
            source_index_version = source_index.get("schema_version")
            if source_index_version != SCHEMA_VERSION:
                if source_index_version not in MIGRATABLE_VERSIONS:
                    raise LearnDataError(
                        f"Unsupported Source Index schema_version {source_index_version!r} "
                        f"in {source_index_path}"
                    )
                candidate_source_index = copy.deepcopy(source_index)
                candidate_source_index["schema_version"] = SCHEMA_VERSION
                source_artifacts.append(
                    (
                        source_index_path,
                        source_index,
                        candidate_source_index,
                        file_revision(source_index_path),
                        "index",
                    )
                )

    if (
        not changed_state_paths
        and not index_changed
        and not legacy_moves
        and not missing_registries
        and not source_artifacts
    ):
        emit(
            {
                "changed": False,
                "learn_root": str(learn_root),
                "discovery": method,
                "backup": None,
                "migrated_topics": [],
                "initialized_source_registries": [],
                "upgraded_source_artifacts": [],
                "archived_legacy_journals": [],
            }
        )
        return 0

    if [path for path, _ in originals] != topic_state_paths(learn_root):
        raise RevisionConflict("Topic state set changed during migration; re-run migrate")
    for path, revision in original_revisions.items():
        if file_revision(path) != revision:
            raise RevisionConflict(f"{path} changed during migration; re-run migrate")
    if file_revision(index_path) != index_revision:
        raise RevisionConflict(f"{index_path} changed during migration; re-run migrate")
    for path, revision in legacy_revisions.items():
        if file_revision(path) != revision:
            raise RevisionConflict(
                f"Legacy journal {path} changed during migration; it was preserved. Re-run migrate."
            )
    for registry_path, _ in missing_registries:
        if file_revision(registry_path) is not None:
            raise RevisionConflict(
                f"Source Registry appeared during migration: {registry_path}; re-run migrate"
            )
    for artifact_path, _, _, revision, _ in source_artifacts:
        if file_revision(artifact_path) != revision:
            raise RevisionConflict(
                f"Source artifact {artifact_path} changed during migration; re-run migrate"
            )

    source_versions = {
        str(state.get("schema_version"))
        for _, state in originals
        if state.get("schema_version") != SCHEMA_VERSION
    }
    if existing_index is not None and existing_index.get("schema_version") != SCHEMA_VERSION:
        source_versions.add(str(existing_index.get("schema_version")))
    if legacy_moves:
        source_versions.add("legacy-topic-journal-layout")
    if missing_registries:
        source_versions.add("missing-source-registry")
    source_versions.update(
        str(original.get("schema_version"))
        for _, original, _, _, _ in source_artifacts
    )

    backup_root = create_backup(
        learn_root,
        [path for path, _ in originals],
        include_index=existing_index is not None,
        moment=moment,
        from_schemas=source_versions,
        extra_paths=legacy_journals + [
            path for path, _, _, _, _ in source_artifacts
        ],
    )
    changed_set = set(changed_state_paths)
    for state_path, state in migrated:
        if state_path in changed_set:
            write_json_atomic(
                state_path,
                state,
                expected_revision=original_revisions[state_path],
            )
        (state_path.parent / "notes").mkdir(parents=True, exist_ok=True)
    for registry_path, topic_id in missing_registries:
        write_json_atomic(
            registry_path,
            empty_source_registry(topic_id, moment),
            expected_revision=None,
        )
    upgraded_source_artifacts: list[str] = []
    for artifact_path, _, candidate, revision, _ in source_artifacts:
        write_json_atomic(
            artifact_path,
            candidate,
            expected_revision=revision,
        )
        upgraded_source_artifacts.append(
            artifact_path.relative_to(learn_root).as_posix()
        )
    if index_changed:
        write_json_atomic(
            index_path,
            candidate_index,
            expected_revision=index_revision,
        )

    moved_legacy: list[dict[str, str]] = []
    for source, destination in legacy_moves:
        if file_revision(source) != legacy_revisions[source]:
            raise RevisionConflict(
                f"Legacy journal {source} changed before archive move; backup is at {backup_root}"
            )
        destination.parent.mkdir(parents=True, exist_ok=True)
        if destination.exists():
            raise RevisionConflict(
                f"Legacy journal destination appeared concurrently: {destination}"
            )
        os.replace(source, destination)
        moved_legacy.append(
            {
                "from": source.relative_to(learn_root).as_posix(),
                "to": destination.relative_to(learn_root).as_posix(),
            }
        )

    errors, warnings = validate_all(learn_root)
    if errors:
        raise LearnDataError(
            "Migration writes completed but validation failed; restore JSON from "
            f"{backup_root}: {'; '.join(errors)}"
        )
    emit(
        {
            "changed": True,
            "learn_root": str(learn_root),
            "discovery": method,
            "backup": str(backup_root),
            "migrated_topics": [path.parent.name for path in changed_state_paths],
            "initialized_source_registries": [
                path.relative_to(learn_root).as_posix()
                for path, _ in missing_registries
            ],
            "upgraded_source_artifacts": upgraded_source_artifacts,
            "archived_legacy_journals": moved_legacy,
            "warnings": warnings,
        }
    )
    return 0


def command_sync_index(args: argparse.Namespace) -> int:
    learn_root, method = discover_learn_root(
        args.learn_root, args.start, args.max_parent_levels
    )
    moment = real_now()
    index_path = learn_root / "index.json"
    for attempt in range(1, MAX_OPTIMISTIC_RETRIES + 1):
        states = load_states(learn_root)
        state_revisions = {path: file_revision(path) for path, _ in states}
        legacy = [
            str(path)
            for path, state in states
            if state.get("schema_version") != SCHEMA_VERSION
        ]
        if legacy:
            raise LearnDataError(
                f"Run migrate before sync-index; non-{SCHEMA_VERSION} Topic states: "
                + ", ".join(legacy)
            )
        index_revision = file_revision(index_path)
        existing = (
            require_object(load_json(index_path), str(index_path))
            if index_path.exists()
            else None
        )
        candidate = build_index(existing, states, moment, activate=args.activate)
        candidate, changed = finalize_index_timestamp(existing, candidate, moment)
        if [path for path, _ in states] != topic_state_paths(learn_root) or any(
            file_revision(path) != revision
            for path, revision in state_revisions.items()
        ):
            if attempt == MAX_OPTIMISTIC_RETRIES:
                raise RevisionConflict("Topic states kept changing during index sync")
            continue
        if changed:
            try:
                write_json_atomic(
                    index_path,
                    candidate,
                    expected_revision=index_revision,
                )
            except RevisionConflict:
                if attempt == MAX_OPTIMISTIC_RETRIES:
                    raise RevisionConflict("index.json kept changing during index sync")
                continue
        if any(
            file_revision(path) != revision
            for path, revision in state_revisions.items()
        ):
            if attempt == MAX_OPTIMISTIC_RETRIES:
                raise RevisionConflict(
                    "Topic state changed immediately after index sync; re-run sync-index"
                )
            continue
        emit(
            {
                "changed": changed,
                "learn_root": str(learn_root),
                "discovery": method,
                "active_topic": candidate.get("active_topic"),
                "topic_count": len(candidate.get("topics", [])),
                "attempts": attempt,
            }
        )
        return 0
    raise RevisionConflict("Unable to synchronize index.json")


def due_items(learn_root: Path, as_of: date) -> list[dict[str, Any]]:
    index_path = learn_root / "index.json"
    index = require_object(load_json(index_path), str(index_path))
    if index.get("schema_version") != SCHEMA_VERSION:
        raise LearnDataError("Run migration before selecting due Review items")

    items: list[dict[str, Any]] = []
    for entry_position, raw_entry in enumerate(require_list(index.get("topics", []), "index.topics")):
        entry = require_object(raw_entry, f"index.topics[{entry_position}]")
        if entry.get("status") == "archived":
            continue
        relative_topic = entry.get("relative_path")
        if not is_relative_safe_path(learn_root, relative_topic):
            raise LearnDataError(f"Unsafe Topic relative_path in index: {relative_topic!r}")
        state_path = learn_root / Path(str(relative_topic).replace("/", os.sep)) / "state.json"
        if not state_path.exists():
            continue
        state = require_object(load_json(state_path), str(state_path))
        if state.get("schema_version") != SCHEMA_VERSION:
            raise LearnDataError(f"Run migration before due Review: {state_path}")
        for concept_position, raw_concept in enumerate(require_list(state.get("concepts", []), f"{state_path}.concepts")):
            concept = require_object(raw_concept, f"{state_path}.concepts[{concept_position}]")
            schedule = concept.get("review_schedule")
            if not isinstance(schedule, dict) or schedule.get("eligible") is not True:
                continue
            if concept.get("priority") in {"low", "defer"}:
                continue
            if concept.get("exposure") == "unseen" or concept.get("learning_status") in {"unseen", "deferred"}:
                continue
            next_review = parse_date(schedule.get("next_review_on"))
            if next_review is None or next_review > as_of:
                continue
            last_result = schedule.get("last_result")
            weak = concept.get("learning_status") == "weak" or last_result in {"incorrect", "unknown"}
            overdue_days = (as_of - next_review).days
            note_path = concept.get("note_path")
            if path_is_in_archive(note_path):
                raise LearnDataError(
                    f"Canonical note_path for {state.get('slug')}/{concept.get('id')} points into _archive"
                )
            items.append(
                {
                    "topic_id": state.get("slug"),
                    "topic": state.get("topic"),
                    "concept_id": concept.get("id"),
                    "concept": concept.get("name"),
                    "priority": concept.get("priority"),
                    "learning_status": concept.get("learning_status"),
                    "last_result": last_result,
                    "next_review_on": next_review.isoformat(),
                    "overdue_days": overdue_days,
                    "state_path": state_path.relative_to(learn_root).as_posix(),
                    "note_path": note_path,
                    "source_grounding_status": (
                        concept.get("source_grounding", {}).get("status")
                        if isinstance(concept.get("source_grounding"), dict)
                        else None
                    ),
                    "_weak_rank": 0 if weak else 1,
                    "_priority_rank": 0 if concept.get("priority") == "high" else 1,
                }
            )

    items.sort(
        key=lambda item: (
            item["_weak_rank"],
            item["_priority_rank"],
            -item["overdue_days"],
            str(item.get("topic_id")),
            str(item.get("concept_id")),
        )
    )
    for item in items:
        item.pop("_weak_rank", None)
        item.pop("_priority_rank", None)
    return items


def command_due(args: argparse.Namespace) -> int:
    learn_root, method = discover_learn_root(
        args.learn_root, args.start, args.max_parent_levels
    )
    try:
        as_of = date.fromisoformat(args.as_of) if args.as_of else real_now().date()
    except ValueError as exc:
        raise LearnDataError("--as-of must be YYYY-MM-DD") from exc
    items = due_items(learn_root, as_of)
    selected = items[: args.limit]
    emit(
        {
            "learn_root": str(learn_root),
            "discovery": method,
            "as_of": as_of.isoformat(),
            "due_total": len(items),
            "batch_limit": args.limit,
            "selected": selected,
            "remaining_after_batch": max(0, len(items) - len(selected)),
        }
    )
    return 0


def continue_route(learn_root: Path, topic_id: str | None = None) -> dict[str, Any]:
    index_path = learn_root / "index.json"
    index = require_object(load_json(index_path), str(index_path))
    if index.get("schema_version") != SCHEMA_VERSION:
        raise LearnDataError("Run migration before resolving the next learning action")
    resolved_topic = topic_id or index.get("active_topic")
    if not isinstance(resolved_topic, str) or not SLUG_PATTERN.fullmatch(
        resolved_topic
    ):
        raise LearnDataError("No active or explicit Topic is available to continue")
    entries = index_topic_lookup(index)
    entry = entries.get(resolved_topic)
    if entry is None:
        raise LearnDataError(f"Topic is not registered in index: {resolved_topic}")
    relative_topic = entry.get("relative_path")
    if not is_relative_safe_path(learn_root, relative_topic):
        raise LearnDataError(f"Unsafe Topic relative_path: {relative_topic!r}")
    state_path = (
        learn_root / Path(str(relative_topic).replace("/", os.sep)) / "state.json"
    )
    state = require_object(load_json(state_path), str(state_path))
    if state.get("schema_version") != SCHEMA_VERSION:
        raise LearnDataError(f"Run migration before continuing Topic {resolved_topic}")
    learning_path_path = state.get("learning_path_path")
    if learning_path_path is not None:
        if learning_path_path != canonical_learning_path(resolved_topic):
            raise LearnDataError(
                f"Unexpected learning_path_path for {resolved_topic}: "
                f"{learning_path_path!r}"
            )
        target = resolve_learn_relative(learn_root, learning_path_path, ".md")
        if not target.is_file():
            raise LearnDataError(
                f"Learning Path is registered but missing: {learning_path_path}"
            )
    return {
        "topic_id": resolved_topic,
        "topic": state.get("topic"),
        "current_mode": state.get("current_mode"),
        "learning_path_path": learning_path_path,
        "next_action": copy.deepcopy(state.get("next_action")),
        "pending_review": copy.deepcopy(state.get("pending_review")),
    }


def command_continue(args: argparse.Namespace) -> int:
    learn_root, method = discover_learn_root(
        args.learn_root, args.start, args.max_parent_levels
    )
    result = continue_route(learn_root, args.topic)
    result.update({"learn_root": str(learn_root), "discovery": method})
    emit(result)
    return 0


def validate_source_registry_summary(
    learn_root: Path, topic_id: str
) -> tuple[list[str], list[str], set[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    source_ids: set[str] = set()
    relative = canonical_source_registry_path(topic_id)
    registry_path = learn_root / Path(relative.replace("/", os.sep))
    if not registry_path.is_file():
        return [f"{relative}: Source Registry is missing"], warnings, source_ids
    try:
        registry = require_object(load_json(registry_path), str(registry_path))
    except LearnDataError as exc:
        return [str(exc)], warnings, source_ids
    if registry.get("schema_version") != SCHEMA_VERSION:
        errors.append(f"{relative}: schema_version must be {SCHEMA_VERSION}")
    if registry.get("topic_id") != topic_id:
        errors.append(f"{relative}: topic_id must be {topic_id}")
    for field in ("created_at", "updated_at"):
        if parse_timestamp(registry.get(field)) is None:
            errors.append(f"{relative}: {field} must be an ISO timestamp with timezone")
    raw_sources = registry.get("sources")
    if not isinstance(raw_sources, list):
        errors.append(f"{relative}: sources must be an array")
        return errors, warnings, source_ids
    for position, source in enumerate(raw_sources):
        label = f"{relative}:sources[{position}]"
        if not isinstance(source, dict):
            errors.append(f"{label}: must be an object")
            continue
        source_id = source.get("source_id")
        if not isinstance(source_id, str) or not re.fullmatch(r"S(?!0+$)[0-9]+", source_id):
            errors.append(f"{label}: invalid source_id")
        elif source_id in source_ids:
            errors.append(f"{relative}: duplicate source_id {source_id}")
        else:
            source_ids.add(source_id)
        if source.get("sync_policy") not in SOURCE_SYNC_POLICIES:
            errors.append(
                f"{label}: sync_policy must use {sorted(SOURCE_SYNC_POLICIES)}"
            )
    return errors, warnings, source_ids


def validate_state(
    learn_root: Path, state_path: Path, state: dict[str, Any]
) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    label = state_path.relative_to(learn_root).as_posix()
    if state.get("schema_version") != SCHEMA_VERSION:
        errors.append(f"{label}: schema_version must be {SCHEMA_VERSION}")
    slug = state.get("slug")
    if not isinstance(slug, str) or not SLUG_PATTERN.fullmatch(slug):
        errors.append(f"{label}: invalid slug")
    if slug != state_path.parent.name:
        errors.append(f"{label}: slug does not match directory")
    if not isinstance(state.get("topic"), str) or not state.get("topic", "").strip():
        errors.append(f"{label}: missing topic name")
    if not isinstance(state.get("category"), str) or not state.get("category", "").strip():
        errors.append(f"{label}: missing category")
    if parse_timestamp(state.get("created_at")) is None:
        errors.append(f"{label}: created_at must be an ISO timestamp with timezone")
    if parse_timestamp(state.get("updated_at")) is None:
        errors.append(f"{label}: updated_at must be an ISO timestamp with timezone")

    registry_source_ids: set[str] = set()
    if isinstance(slug, str) and SLUG_PATTERN.fullmatch(slug):
        registry_errors, registry_warnings, registry_source_ids = (
            validate_source_registry_summary(learn_root, slug)
        )
        errors.extend(registry_errors)
        warnings.extend(registry_warnings)

    overview_path = state.get("overview_path")
    expected_overview = canonical_overview_path(slug) if isinstance(slug, str) else None
    if "overview_path" not in state:
        errors.append(f"{label}: overview_path must be present (string or null)")
    elif overview_path is not None:
        if not is_relative_safe_path(learn_root, overview_path):
            errors.append(f"{label}: unsafe overview_path")
        elif overview_path != expected_overview:
            errors.append(f"{label}: overview_path must be {expected_overview}")
        elif not (learn_root / Path(overview_path.replace("/", os.sep))).is_file():
            errors.append(f"{label}: overview_path does not exist")
    else:
        survey_for_overview = state.get("survey")
        if isinstance(survey_for_overview, dict):
            survey_complete = (
                survey_for_overview.get("conceptual_preload_status") == "done"
                and survey_for_overview.get("knowledge_map_status") == "ready"
                and survey_for_overview.get("prototype_status")
                in {"passed", "blocked", "not_applicable"}
            )
            if survey_complete:
                warnings.append(f"{label}: completed Survey is eligible for Overview lazy backfill")

    learning_path_path = state.get("learning_path_path")
    expected_learning_path = canonical_learning_path(slug) if isinstance(slug, str) else None
    if "learning_path_path" not in state:
        errors.append(f"{label}: learning_path_path must be present (string or null)")
    elif learning_path_path is not None:
        if not is_relative_safe_path(learn_root, learning_path_path):
            errors.append(f"{label}: unsafe learning_path_path")
        elif learning_path_path != expected_learning_path:
            errors.append(
                f"{label}: learning_path_path must be {expected_learning_path}"
            )
        elif not (
            learn_root / Path(learning_path_path.replace("/", os.sep))
        ).is_file():
            errors.append(f"{label}: learning_path_path does not exist")

    raw_concepts = state.get("concepts", [])
    if not isinstance(raw_concepts, list):
        errors.append(f"{label}: concepts must be an array")
        return errors, warnings
    concept_ids: set[str] = set()
    for position, raw_concept in enumerate(raw_concepts):
        if not isinstance(raw_concept, dict):
            errors.append(f"{label}: concepts[{position}] must be an object")
            continue
        concept_id = raw_concept.get("id")
        concept_label = f"{label}:concept[{concept_id or position}]"
        if not isinstance(concept_id, str) or not SLUG_PATTERN.fullmatch(concept_id):
            errors.append(f"{concept_label}: invalid id")
        elif concept_id in concept_ids:
            errors.append(f"{concept_label}: duplicate id")
        else:
            concept_ids.add(concept_id)
        if not isinstance(raw_concept.get("important_errors", []), list):
            errors.append(f"{concept_label}: important_errors must be an array")
        else:
            for error_position, error_record in enumerate(
                raw_concept.get("important_errors", [])
            ):
                if not isinstance(error_record, dict):
                    continue
                for time_field in ("created_at", "updated_at", "recorded_at"):
                    value = error_record.get(time_field)
                    if value is not None and parse_timestamp(value) is None:
                        errors.append(
                            f"{concept_label}: important_errors[{error_position}].{time_field} "
                            "must be an ISO timestamp with timezone"
                        )
        if not isinstance(raw_concept.get("value_signals", {}), dict):
            errors.append(f"{concept_label}: value_signals must be an object")
        grounding = raw_concept.get("source_grounding")
        if not isinstance(grounding, dict):
            errors.append(f"{concept_label}: source_grounding must be an object")
        else:
            grounding_status = grounding.get("status")
            if grounding_status not in SOURCE_GROUNDING_STATUSES:
                errors.append(
                    f"{concept_label}: source_grounding.status must use "
                    f"{sorted(SOURCE_GROUNDING_STATUSES)}"
                )
            grounding_source_ids = grounding.get("source_ids")
            if not isinstance(grounding_source_ids, list) or any(
                not isinstance(source_id, str) for source_id in grounding_source_ids
            ):
                errors.append(f"{concept_label}: source_grounding.source_ids must be strings")
            else:
                if len(set(grounding_source_ids)) != len(grounding_source_ids):
                    errors.append(f"{concept_label}: source_grounding.source_ids has duplicates")
                missing_sources = [
                    source_id
                    for source_id in grounding_source_ids
                    if source_id not in registry_source_ids
                ]
                if missing_sources:
                    errors.append(
                        f"{concept_label}: source_grounding references missing current Topic "
                        f"Sources {missing_sources}"
                    )
                if grounding_status == "verified" and not grounding_source_ids:
                    errors.append(
                        f"{concept_label}: verified source_grounding needs at least one source_id"
                    )
            last_verified_at = grounding.get("last_verified_at")
            if last_verified_at is not None and parse_timestamp(last_verified_at) is None:
                errors.append(
                    f"{concept_label}: source_grounding.last_verified_at must be null or an "
                    "ISO timestamp with timezone"
                )
        learning_evidence = raw_concept.get("learning_evidence")
        if learning_evidence is not None:
            if not isinstance(learning_evidence, dict):
                errors.append(f"{concept_label}: learning_evidence must be an object")
            else:
                teaching_delivery = learning_evidence.get("teaching_delivery")
                understanding = learning_evidence.get("understanding")
                practice_evidence = learning_evidence.get("practice")
                review_evidence = learning_evidence.get("review")
                if teaching_delivery not in TEACHING_DELIVERY_STATUSES:
                    errors.append(
                        f"{concept_label}: learning_evidence.teaching_delivery must use "
                        f"{sorted(TEACHING_DELIVERY_STATUSES)}"
                    )
                if understanding not in UNDERSTANDING_EVIDENCE_STATUSES:
                    errors.append(
                        f"{concept_label}: learning_evidence.understanding must use "
                        f"{sorted(UNDERSTANDING_EVIDENCE_STATUSES)}"
                    )
                if practice_evidence not in PRACTICE_EVIDENCE_STATUSES:
                    errors.append(
                        f"{concept_label}: learning_evidence.practice must use "
                        f"{sorted(PRACTICE_EVIDENCE_STATUSES)}"
                    )
                if review_evidence not in REVIEW_EVIDENCE_STATUSES:
                    errors.append(
                        f"{concept_label}: learning_evidence.review must use "
                        f"{sorted(REVIEW_EVIDENCE_STATUSES)}"
                    )
                evidence_updated_at = learning_evidence.get("updated_at")
                if parse_timestamp(evidence_updated_at) is None:
                    errors.append(
                        f"{concept_label}: learning_evidence.updated_at must be an ISO "
                        "timestamp with timezone"
                    )
                confidence = raw_concept.get("confidence")
                has_demonstrated_evidence = (
                    understanding == "demonstrated"
                    or practice_evidence == "verified"
                    or review_evidence == "validated"
                )
                if confidence in {"medium", "high"} and not has_demonstrated_evidence:
                    errors.append(
                        f"{concept_label}: confidence {confidence} needs demonstrated "
                        "understanding, verified practice, or validated review evidence"
                    )
        tutorial_issues = raw_concept.get("tutorial_issues")
        if tutorial_issues is not None:
            if not isinstance(tutorial_issues, list):
                errors.append(f"{concept_label}: tutorial_issues must be an array")
            else:
                for issue_position, issue in enumerate(tutorial_issues):
                    issue_label = f"{concept_label}:tutorial_issues[{issue_position}]"
                    if not isinstance(issue, dict):
                        errors.append(f"{issue_label}: must be an object")
                        continue
                    if issue.get("kind") not in TUTORIAL_ISSUE_KINDS:
                        errors.append(
                            f"{issue_label}: kind must use {sorted(TUTORIAL_ISSUE_KINDS)}"
                        )
                    if not isinstance(issue.get("summary"), str) or not issue.get("summary", "").strip():
                        errors.append(f"{issue_label}: summary must be a non-empty string")
                    if parse_timestamp(issue.get("recorded_at")) is None:
                        errors.append(
                            f"{issue_label}: recorded_at must be an ISO timestamp with timezone"
                        )
        tutorial_quality = raw_concept.get("tutorial_quality")
        if tutorial_quality is not None:
            if not isinstance(tutorial_quality, dict):
                errors.append(f"{concept_label}: tutorial_quality must be an object")
            else:
                tutorial_status = tutorial_quality.get("status")
                uses_split_quality = any(
                    field in tutorial_quality
                    for field in (
                        "structural_status",
                        "self_sufficiency_status",
                        "human_validation",
                    )
                )
                if tutorial_status is not None and uses_split_quality:
                    errors.append(
                        f"{concept_label}: tutorial_quality cannot mix legacy status with "
                        "split validation fields"
                    )
                elif tutorial_status is not None:
                    if tutorial_status not in TUTORIAL_QUALITY_STATUSES:
                        errors.append(
                            f"{concept_label}: legacy tutorial_quality.status must use "
                            f"{sorted(TUTORIAL_QUALITY_STATUSES)}"
                        )
                    else:
                        warnings.append(
                            f"{concept_label}: legacy tutorial_quality.status is preserved; "
                            "split validation is pending lazy tutorial refresh"
                        )
                elif uses_split_quality:
                    structural_status = tutorial_quality.get("structural_status")
                    self_sufficiency_status = tutorial_quality.get(
                        "self_sufficiency_status"
                    )
                    if structural_status not in TUTORIAL_STRUCTURAL_STATUSES:
                        errors.append(
                            f"{concept_label}: tutorial_quality.structural_status must use "
                            f"{sorted(TUTORIAL_STRUCTURAL_STATUSES)}"
                        )
                    if self_sufficiency_status not in TUTORIAL_SELF_SUFFICIENCY_STATUSES:
                        errors.append(
                            f"{concept_label}: tutorial_quality.self_sufficiency_status must use "
                            f"{sorted(TUTORIAL_SELF_SUFFICIENCY_STATUSES)}"
                        )
                    if (
                        self_sufficiency_status == "candidate"
                        and structural_status != "passed"
                    ):
                        errors.append(
                            f"{concept_label}: self-sufficiency candidate requires structural passed"
                        )
                    human_validation = tutorial_quality.get("human_validation")
                    if not isinstance(human_validation, dict):
                        errors.append(
                            f"{concept_label}: tutorial_quality.human_validation must be an object"
                        )
                    else:
                        human_status = human_validation.get("status")
                        method = human_validation.get("method")
                        validated_at = human_validation.get("validated_at")
                        evidence_path = human_validation.get("evidence_path")
                        if human_status not in HUMAN_VALIDATION_STATUSES:
                            errors.append(
                                f"{concept_label}: human_validation.status must use "
                                f"{sorted(HUMAN_VALIDATION_STATUSES)}"
                            )
                        elif human_status == "not_tested":
                            if any(
                                value is not None
                                for value in (method, validated_at, evidence_path)
                            ):
                                errors.append(
                                    f"{concept_label}: not_tested human validation cannot "
                                    "claim method, time, or evidence"
                                )
                        else:
                            if method not in HUMAN_VALIDATION_METHODS:
                                errors.append(
                                    f"{concept_label}: tested human validation needs method from "
                                    f"{sorted(HUMAN_VALIDATION_METHODS)}"
                                )
                            if parse_timestamp(validated_at) is None:
                                errors.append(
                                    f"{concept_label}: tested human validation needs validated_at"
                                )
                            if evidence_path is not None and not is_relative_safe_path(
                                learn_root, evidence_path
                            ):
                                errors.append(
                                    f"{concept_label}: unsafe human validation evidence_path"
                                )
                else:
                    errors.append(
                        f"{concept_label}: tutorial_quality must use legacy status or split "
                        "validation fields"
                    )
                tutorial_checked_at = tutorial_quality.get("checked_at")
                if parse_timestamp(tutorial_checked_at) is None:
                    errors.append(
                        f"{concept_label}: tutorial_quality.checked_at must be an ISO "
                        "timestamp with timezone"
                    )
                missing = tutorial_quality.get("missing", [])
                if not isinstance(missing, list) or any(
                    not isinstance(item, str) or not item.strip() for item in missing
                ):
                    errors.append(
                        f"{concept_label}: tutorial_quality.missing must be strings"
                    )
        note_path = raw_concept.get("note_path")
        if note_path is not None:
            if path_is_in_archive(note_path):
                errors.append(f"{concept_label}: canonical note_path must not point into _archive")
            elif not is_relative_safe_path(learn_root, note_path):
                errors.append(f"{concept_label}: unsafe note_path")
            elif not (learn_root / Path(note_path.replace("/", os.sep))).is_file():
                errors.append(f"{concept_label}: note_path does not exist")
        schedule = raw_concept.get("review_schedule")
        if schedule is not None:
            if not isinstance(schedule, dict):
                errors.append(f"{concept_label}: review_schedule must be object or null")
            elif schedule.get("eligible") is True:
                if schedule.get("interval_days") not in INTERVALS:
                    errors.append(f"{concept_label}: interval_days must use {INTERVALS}")
                if parse_date(schedule.get("next_review_on")) is None:
                    errors.append(f"{concept_label}: eligible schedule needs next_review_on")
                last_review_at = schedule.get("last_review_at")
                if last_review_at is not None and parse_timestamp(last_review_at) is None:
                    errors.append(
                        f"{concept_label}: review_schedule.last_review_at must be an ISO "
                        "timestamp with timezone"
                    )
        for time_field in ("last_practice", "last_review"):
            value = raw_concept.get(time_field)
            if value is not None and parse_timestamp(value) is None:
                if parse_date(value) is not None:
                    warnings.append(
                        f"{concept_label}: {time_field} is a legacy date-only value; "
                        "future writes must use real timezone-aware time"
                    )
                else:
                    errors.append(
                        f"{concept_label}: {time_field} must be an ISO timestamp with timezone"
                    )

    survey = state.get("survey")
    if isinstance(survey, dict):
        prototype_path = survey.get("prototype_path")
        if prototype_path is not None:
            if not is_relative_safe_path(learn_root, prototype_path):
                errors.append(f"{label}: unsafe survey.prototype_path")
            elif not (learn_root / Path(prototype_path.replace("/", os.sep))).exists():
                errors.append(f"{label}: survey.prototype_path does not exist")
        survey_completed = survey.get("completed_at")
        if survey_completed is not None and parse_timestamp(survey_completed) is None:
            errors.append(f"{label}: survey.completed_at must be an ISO timestamp with timezone")
        verification = survey.get("source_verification")
        if isinstance(verification, dict):
            checked_at = verification.get("checked_at")
            if checked_at is not None and parse_date(checked_at) is None:
                errors.append(
                    f"{label}: survey.source_verification.checked_at must be a date or ISO timestamp"
                )
            freshness = verification.get("freshness")
            if freshness not in SOURCE_FRESHNESS_STATUSES:
                errors.append(
                    f"{label}: survey.source_verification.freshness must use "
                    f"{sorted(SOURCE_FRESHNESS_STATUSES)}"
                )
            verification_source_ids = verification.get("source_ids")
            if not isinstance(verification_source_ids, list) or any(
                not isinstance(source_id, str) for source_id in verification_source_ids
            ):
                errors.append(
                    f"{label}: survey.source_verification.source_ids must be strings"
                )
            else:
                missing_sources = [
                    source_id
                    for source_id in verification_source_ids
                    if source_id not in registry_source_ids
                ]
                if missing_sources:
                    errors.append(
                        f"{label}: survey.source_verification references missing current Topic "
                        f"Sources {missing_sources}"
                    )
        for guidance_field in (
            "prerequisite_assessment_status",
            "primer_status",
            "guided_walkthrough_status",
        ):
            guidance_value = survey.get(guidance_field)
            if guidance_value is not None and guidance_value not in GUIDANCE_STATUSES:
                errors.append(
                    f"{label}: survey.{guidance_field} must use "
                    f"{sorted(GUIDANCE_STATUSES)}"
                )
        runtime = survey.get("runtime_verification")
        if runtime is not None:
            if not isinstance(runtime, dict):
                errors.append(f"{label}: survey.runtime_verification must be an object")
            else:
                runtime_status = runtime.get("status")
                if runtime_status not in RUNTIME_VERIFICATION_STATUSES:
                    errors.append(
                        f"{label}: survey.runtime_verification.status must use "
                        f"{sorted(RUNTIME_VERIFICATION_STATUSES)}"
                    )
                runtime_checked_at = runtime.get("checked_at")
                if runtime_status in {"passed", "failed", "unavailable"}:
                    if parse_timestamp(runtime_checked_at) is None:
                        errors.append(
                            f"{label}: runtime status {runtime_status} needs checked_at "
                            "with timezone"
                        )
                elif runtime_checked_at is not None and parse_timestamp(
                    runtime_checked_at
                ) is None:
                    errors.append(
                        f"{label}: survey.runtime_verification.checked_at must be null "
                        "or an ISO timestamp with timezone"
                    )

    for record_field in ("practice_records", "review_records"):
        records = state.get(record_field, [])
        if not isinstance(records, list):
            errors.append(f"{label}: {record_field} must be an array")
            continue
        for position, record in enumerate(records):
            record_label = f"{label}:{record_field}[{position}]"
            if not isinstance(record, dict):
                errors.append(f"{record_label}: must be an object")
                continue
            record_path = record.get("path")
            if not is_relative_safe_path(learn_root, record_path):
                errors.append(f"{record_label}: unsafe or missing path")
            elif not (learn_root / Path(record_path.replace("/", os.sep))).exists():
                errors.append(f"{record_label}: path does not exist")
            for concept_ref in record.get("covered_concepts", []):
                if concept_ref not in concept_ids:
                    errors.append(f"{record_label}: references missing concept {concept_ref}")
            single_ref = record.get("concept_id")
            if single_ref is not None and single_ref not in concept_ids:
                errors.append(f"{record_label}: references missing concept {single_ref}")
            record_date = record.get("date")
            if record_date is not None and parse_date(record_date) is None:
                errors.append(f"{record_label}: date must be YYYY-MM-DD")
            for time_field in ("created_at", "updated_at", "answered_at", "completed_at"):
                value = record.get(time_field)
                if value is not None and parse_timestamp(value) is None:
                    errors.append(
                        f"{record_label}: {time_field} must be an ISO timestamp with timezone"
                    )

    pending = state.get("pending_review")
    if pending is not None:
        if not isinstance(pending, dict):
            errors.append(f"{label}: pending_review must be an object or null")
        else:
            pending_path = pending.get("path")
            if not is_relative_safe_path(learn_root, pending_path):
                errors.append(f"{label}: pending_review has unsafe or missing path")
            elif not (learn_root / Path(pending_path.replace("/", os.sep))).is_file():
                errors.append(f"{label}: pending_review path does not exist")
            for concept_ref in pending.get("covered_concepts", []):
                if concept_ref not in concept_ids:
                    errors.append(f"{label}: pending_review references missing concept {concept_ref}")
            started_at = pending.get("started_at")
            if started_at is not None and parse_timestamp(started_at) is None:
                errors.append(
                    f"{label}: pending_review.started_at must be an ISO timestamp with timezone"
                )

    for field in ("deferred_topics", "weak_areas"):
        refs = state.get(field, [])
        if not isinstance(refs, list):
            errors.append(f"{label}: {field} must be an array")
        else:
            missing = [ref for ref in refs if ref not in concept_ids]
            if missing:
                errors.append(f"{label}: {field} references missing concepts {missing}")
    next_action = state.get("next_action")
    if isinstance(next_action, dict):
        concept_ref = next_action.get("concept_id")
        if concept_ref is not None and concept_ref not in concept_ids:
            errors.append(f"{label}: next_action references missing concept {concept_ref}")
    deep_dives = state.get("completed_deep_dives", [])
    if not isinstance(deep_dives, list):
        errors.append(f"{label}: completed_deep_dives must be an array")
    else:
        for position, record in enumerate(deep_dives):
            if not isinstance(record, dict):
                errors.append(f"{label}: completed_deep_dives[{position}] must be an object")
            elif record.get("concept_id") not in concept_ids:
                errors.append(
                    f"{label}: completed_deep_dives[{position}] references missing concept {record.get('concept_id')}"
                )
            elif record.get("completed_at") is not None and parse_timestamp(
                record.get("completed_at")
            ) is None:
                errors.append(
                    f"{label}: completed_deep_dives[{position}].completed_at must be an "
                    "ISO timestamp with timezone"
                )
    teaching = state.get("teaching_strategy")
    if teaching is not None:
        if not isinstance(teaching, dict):
            errors.append(f"{label}: teaching_strategy must be an object or null")
        else:
            if teaching.get("mode") not in TEACHING_MODES:
                errors.append(
                    f"{label}: teaching_strategy.mode must use {sorted(TEACHING_MODES)}"
                )
            if teaching.get("prerequisite_distance") not in PREREQUISITE_DISTANCES:
                errors.append(
                    f"{label}: teaching_strategy.prerequisite_distance must use "
                    f"{sorted(PREREQUISITE_DISTANCES)}"
                )
            basis = teaching.get("basis")
            if not isinstance(basis, list) or any(
                not isinstance(item, str) or not item.strip() for item in basis
            ):
                errors.append(
                    f"{label}: teaching_strategy.basis must be an array of non-empty strings"
                )
            transfer_from = teaching.get("transfer_from", [])
            if not isinstance(transfer_from, list) or any(
                not isinstance(item, str) or not item.strip()
                for item in transfer_from
            ):
                errors.append(
                    f"{label}: teaching_strategy.transfer_from must be strings"
                )
            if parse_timestamp(teaching.get("assessed_at")) is None:
                errors.append(
                    f"{label}: teaching_strategy.assessed_at must be an ISO timestamp "
                    "with timezone"
                )
            scope = teaching.get("scope")
            if not isinstance(scope, dict) or scope.get("kind") not in TEACHING_SCOPE_KINDS:
                errors.append(
                    f"{label}: teaching_strategy.scope.kind must use "
                    f"{sorted(TEACHING_SCOPE_KINDS)}"
                )
            elif scope.get("kind") == "concept":
                if scope.get("concept_id") not in concept_ids:
                    errors.append(
                        f"{label}: teaching_strategy scope references missing concept "
                        f"{scope.get('concept_id')}"
                    )
    return errors, warnings


def validate_all(learn_root: Path) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    index_path = learn_root / "index.json"
    if not index_path.exists():
        return ["index.json is missing"], warnings
    try:
        index = require_object(load_json(index_path), str(index_path))
    except LearnDataError as exc:
        return [str(exc)], warnings
    if index.get("schema_version") != SCHEMA_VERSION:
        errors.append(f"index.json: schema_version must be {SCHEMA_VERSION}")
    if parse_timestamp(index.get("created_at")) is None:
        errors.append("index.json: created_at must be an ISO timestamp with timezone")
    if parse_timestamp(index.get("updated_at")) is None:
        errors.append("index.json: updated_at must be an ISO timestamp with timezone")

    raw_entries = index.get("topics", [])
    if not isinstance(raw_entries, list):
        return errors + ["index.json: topics must be an array"], warnings
    ids: set[str] = set()
    active_entries: list[str] = []
    for position, raw_entry in enumerate(raw_entries):
        if not isinstance(raw_entry, dict):
            errors.append(f"index.json: topics[{position}] must be an object")
            continue
        topic_id = raw_entry.get("id")
        if not isinstance(topic_id, str) or not SLUG_PATTERN.fullmatch(topic_id):
            errors.append(f"index.json: topics[{position}] has invalid id")
            continue
        if topic_id in ids:
            errors.append(f"index.json: duplicate Topic id {topic_id}")
        ids.add(topic_id)
        if raw_entry.get("status") == "active":
            active_entries.append(topic_id)
        if raw_entry.get("status") not in {"active", "paused", "completed", "archived"}:
            errors.append(f"index.json: Topic {topic_id} has invalid status")
        if not isinstance(raw_entry.get("category"), str) or not raw_entry.get("category", "").strip():
            errors.append(f"index.json: Topic {topic_id} has invalid category")
        for timestamp_field in ("created_at", "updated_at", "last_accessed_at"):
            if parse_timestamp(raw_entry.get(timestamp_field)) is None:
                errors.append(
                    f"index.json: Topic {topic_id} {timestamp_field} must be an ISO timestamp with timezone"
                )
        relative = raw_entry.get("relative_path")
        if not is_relative_safe_path(learn_root, relative):
            errors.append(f"index.json: Topic {topic_id} has unsafe relative_path")
            continue
        state_path = learn_root / Path(str(relative).replace("/", os.sep)) / "state.json"
        if not state_path.exists():
            warnings.append(f"index.json: Topic {topic_id} has no state.json")
            continue
        try:
            state = require_object(load_json(state_path), str(state_path))
            state_errors, state_warnings = validate_state(learn_root, state_path, state)
            errors.extend(state_errors)
            warnings.extend(state_warnings)
        except LearnDataError as exc:
            errors.append(str(exc))

    active_topic = index.get("active_topic")
    if active_topic is not None and active_topic not in ids:
        errors.append("index.json: active_topic does not exist in topics")
    if active_topic is None and active_entries:
        errors.append("index.json: an entry is active while active_topic is null")
    if active_topic is not None and active_entries != [active_topic]:
        errors.append("index.json: exactly one active entry must match active_topic")
    for legacy_path in legacy_topic_journal_paths(learn_root):
        warnings.append(
            f"{legacy_path.relative_to(learn_root).as_posix()}: legacy time summary is in "
            "the Topic root; run migrate to archive it under journals/legacy/"
        )
    return errors, warnings


def command_validate(args: argparse.Namespace) -> int:
    learn_root, method = discover_learn_root(
        args.learn_root, args.start, args.max_parent_levels
    )
    errors, warnings = validate_all(learn_root)
    emit(
        {
            "valid": not errors,
            "learn_root": str(learn_root),
            "discovery": method,
            "errors": errors,
            "warnings": warnings,
        }
    )
    return 0 if not errors else 1


def add_discovery_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--learn-root",
        help="Explicit .learn directory, or a directory that contains .learn",
    )
    parser.add_argument("--start", help="Directory where bounded discovery starts")
    parser.add_argument(
        "--max-parent-levels",
        type=int,
        default=8,
        choices=range(0, 33),
        metavar="0..32",
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    discover_parser = subparsers.add_parser("discover", help="Find a portable .learn root")
    add_discovery_arguments(discover_parser)
    discover_parser.set_defaults(handler=command_discover)

    time_parser = subparsers.add_parser(
        "time", help="Return real system time, date, ISO week, and current journal path"
    )
    time_parser.set_defaults(handler=command_time)

    revision_parser = subparsers.add_parser(
        "revision", help="Return the SHA-256 optimistic-concurrency revision of a file"
    )
    add_discovery_arguments(revision_parser)
    revision_parser.add_argument("--path", required=True, help="Path relative to .learn")
    revision_parser.set_defaults(handler=command_revision)

    commit_parser = subparsers.add_parser(
        "commit-json",
        help="Three-way merge and atomically commit a structured JSON update",
    )
    add_discovery_arguments(commit_parser)
    commit_parser.add_argument("--path", required=True, help="JSON path relative to .learn")
    commit_parser.add_argument(
        "--base-file", required=True, help="JSON snapshot used to prepare the candidate"
    )
    commit_parser.add_argument(
        "--candidate-file", required=True, help="Desired JSON document based on the snapshot"
    )
    commit_parser.add_argument(
        "--create", action="store_true", help="Allow intentional creation when target is absent"
    )
    commit_parser.set_defaults(handler=command_commit_json)

    inspect_markdown_parser = subparsers.add_parser(
        "inspect-markdown",
        help="List Markdown section paths and body hashes without changing the file",
    )
    add_discovery_arguments(inspect_markdown_parser)
    inspect_markdown_parser.add_argument(
        "--path", required=True, help="Markdown path relative to .learn"
    )
    inspect_markdown_parser.set_defaults(handler=command_inspect_markdown)

    merge_markdown_parser = subparsers.add_parser(
        "merge-markdown",
        help="Optimistically merge only named Markdown sections",
    )
    add_discovery_arguments(merge_markdown_parser)
    merge_markdown_parser.add_argument(
        "--path", required=True, help="Markdown path relative to .learn"
    )
    merge_markdown_parser.add_argument(
        "--updates-file", required=True, help="JSON section-update specification"
    )
    merge_markdown_parser.set_defaults(handler=command_merge_markdown)

    migrate_parser = subparsers.add_parser(
        "migrate", help="Safely migrate 0.5 through 0.6.3 data to 0.6.4"
    )
    add_discovery_arguments(migrate_parser)
    migrate_parser.set_defaults(handler=command_migrate)

    sync_parser = subparsers.add_parser(
        "sync-index", help="Synchronize Topic-level index metadata"
    )
    add_discovery_arguments(sync_parser)
    sync_parser.add_argument("--activate", help="Topic id to activate")
    sync_parser.set_defaults(handler=command_sync_index)

    due_parser = subparsers.add_parser(
        "due", help="Select a bounded, deterministically ranked due Review batch"
    )
    add_discovery_arguments(due_parser)
    due_parser.add_argument("--as-of", help="Review date in YYYY-MM-DD; defaults to today")
    due_parser.add_argument(
        "--limit",
        type=int,
        default=5,
        choices=range(1, MAX_DUE_BATCH + 1),
        metavar=f"1..{MAX_DUE_BATCH}",
    )
    due_parser.set_defaults(handler=command_due)

    continue_parser = subparsers.add_parser(
        "continue", help="Resolve the persisted next learning action without guessing"
    )
    add_discovery_arguments(continue_parser)
    continue_parser.add_argument("--topic", help="Explicit Topic id; defaults to active")
    continue_parser.set_defaults(handler=command_continue)

    validate_parser = subparsers.add_parser(
        "validate", help="Validate index, Topic states, references, and schedules"
    )
    add_discovery_arguments(validate_parser)
    validate_parser.set_defaults(handler=command_validate)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.handler(args))
    except LearnDataError as exc:
        emit({"error": str(exc), "command": args.command})
        return 2


if __name__ == "__main__":
    sys.exit(main())
