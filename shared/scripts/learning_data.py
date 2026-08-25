#!/usr/bin/env python3
"""Deterministic helpers for the V0.6.1-alpha portable .learn data package.

The script intentionally handles only discovery, safe migration, Topic index
synchronization, due-item selection, and structural validation. Knowledge Note
and Overview content and learning judgments remain the responsibility of the
learning skills.
"""

from __future__ import annotations

import argparse
import copy
import json
import os
import re
import shutil
import sys
import tempfile
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any


SCHEMA_VERSION = "0.6.1-alpha"
LEGACY_VERSION = "0.5-alpha"
PREVIOUS_VERSION = "0.6-alpha"
MIGRATABLE_VERSIONS = {LEGACY_VERSION, PREVIOUS_VERSION}
INTERVALS = (1, 3, 7, 14, 30, 60)
MAX_DUE_BATCH = 7
SLUG_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
LEGACY_VALUE_FIELDS = {
    "project_value": "project",
    "interview_value": "interview",
    "dependency_value": "dependency",
}


class LearnDataError(RuntimeError):
    """A user-actionable data or schema error."""


def real_now() -> datetime:
    return datetime.now().astimezone().replace(microsecond=0)


def iso_now(moment: datetime | None = None) -> str:
    return (moment or real_now()).isoformat(timespec="seconds")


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


def write_json_atomic(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temp_name = tempfile.mkstemp(
        dir=str(path.parent), prefix=f".{path.name}.", suffix=".tmp"
    )
    temp_path = Path(temp_name)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(json_text(data))
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_path, path)
        load_json(path)
    finally:
        if temp_path.exists():
            temp_path.unlink()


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

    raise LearnDataError(
        "No .learn directory found in the current directory or bounded parent search; provide --learn-root."
    )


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


def path_is_in_archive(value: Any) -> bool:
    if not isinstance(value, str) or not value.strip():
        return False
    normalized = value.replace("\\", "/")
    return any(part.lower() == "_archive" for part in normalized.split("/") if part)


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
        if version not in {None, LEGACY_VERSION, PREVIOUS_VERSION, SCHEMA_VERSION}:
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
    stem = f"migration-to-0.6.1-{moment.strftime('%Y%m%d-%H%M%S%z')}"
    candidate = learn_root / "backups" / stem
    counter = 2
    while candidate.exists():
        candidate = learn_root / "backups" / f"{stem}-{counter}"
        counter += 1
    return candidate


def create_backup(
    learn_root: Path,
    state_paths: list[Path],
    include_index: bool,
    moment: datetime,
    from_schemas: set[str],
) -> Path:
    backup_root = unique_backup_dir(learn_root, moment)
    copied: list[str] = []
    for state_path in state_paths:
        relative = state_path.relative_to(learn_root)
        destination = backup_root / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(state_path, destination)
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


def command_migrate(args: argparse.Namespace) -> int:
    learn_root, method = discover_learn_root(
        args.learn_root, args.start, args.max_parent_levels
    )
    moment = real_now()
    originals = load_states(learn_root)
    migrated: list[tuple[Path, dict[str, Any]]] = []
    changed_state_paths: list[Path] = []
    for state_path, state in originals:
        candidate, changed = migrate_state(state, state_path, moment)
        migrated.append((state_path, candidate))
        if changed:
            changed_state_paths.append(state_path)

    index_path = learn_root / "index.json"
    existing_index = (
        require_object(load_json(index_path), str(index_path)) if index_path.exists() else None
    )
    candidate_index = build_index(existing_index, migrated, moment)
    candidate_index, index_changed = finalize_index_timestamp(
        existing_index, candidate_index, moment
    )

    if not changed_state_paths and not index_changed:
        emit(
            {
                "changed": False,
                "learn_root": str(learn_root),
                "discovery": method,
                "backup": None,
                "migrated_topics": [],
            }
        )
        return 0

    source_versions = {
        str(state.get("schema_version"))
        for _, state in originals
        if state.get("schema_version") != SCHEMA_VERSION
    }
    if existing_index is not None and existing_index.get("schema_version") != SCHEMA_VERSION:
        source_versions.add(str(existing_index.get("schema_version")))

    backup_root = create_backup(
        learn_root,
        [path for path, _ in originals],
        include_index=existing_index is not None,
        moment=moment,
        from_schemas=source_versions,
    )
    changed_set = set(changed_state_paths)
    for state_path, state in migrated:
        if state_path in changed_set:
            write_json_atomic(state_path, state)
        (state_path.parent / "notes").mkdir(parents=True, exist_ok=True)
    if index_changed:
        write_json_atomic(index_path, candidate_index)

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
            "warnings": warnings,
        }
    )
    return 0


def command_sync_index(args: argparse.Namespace) -> int:
    learn_root, method = discover_learn_root(
        args.learn_root, args.start, args.max_parent_levels
    )
    moment = real_now()
    states = load_states(learn_root)
    legacy = [str(path) for path, state in states if state.get("schema_version") != SCHEMA_VERSION]
    if legacy:
        raise LearnDataError(
            "Run migrate before sync-index; non-0.6.1 Topic states: " + ", ".join(legacy)
        )
    index_path = learn_root / "index.json"
    existing = require_object(load_json(index_path), str(index_path)) if index_path.exists() else None
    candidate = build_index(existing, states, moment, activate=args.activate)
    candidate, changed = finalize_index_timestamp(existing, candidate, moment)
    if changed:
        write_json_atomic(index_path, candidate)
    emit(
        {
            "changed": changed,
            "learn_root": str(learn_root),
            "discovery": method,
            "active_topic": candidate.get("active_topic"),
            "topic_count": len(candidate.get("topics", [])),
        }
    )
    return 0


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
        as_of = date.fromisoformat(args.as_of) if args.as_of else date.today()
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
        if not isinstance(raw_concept.get("value_signals", {}), dict):
            errors.append(f"{concept_label}: value_signals must be an object")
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

    survey = state.get("survey")
    if isinstance(survey, dict):
        prototype_path = survey.get("prototype_path")
        if prototype_path is not None:
            if not is_relative_safe_path(learn_root, prototype_path):
                errors.append(f"{label}: unsafe survey.prototype_path")
            elif not (learn_root / Path(prototype_path.replace("/", os.sep))).exists():
                errors.append(f"{label}: survey.prototype_path does not exist")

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

    migrate_parser = subparsers.add_parser(
        "migrate", help="Safely migrate 0.5/0.6 state and create the 0.6.1 index"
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
