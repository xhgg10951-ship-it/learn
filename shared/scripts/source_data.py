#!/usr/bin/env python3
"""Deterministic Source Registry helpers for V0.6.5-alpha .learn topics."""

from __future__ import annotations

import argparse
import copy
import math
import os
import re
import sys
import unicodedata
from pathlib import Path
from typing import Any
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

import learning_data as ld


SOURCE_SCHEMA_VERSION = ld.SCHEMA_VERSION
SOURCE_ID_PATTERN = re.compile(r"^S(?!0+$)([0-9]+)$")
SHA256_PATTERN = re.compile(r"^[0-9a-f]{64}$")
SOURCE_TYPES = {
    "official_api",
    "official_docs",
    "migration_guide",
    "release_notes",
    "official_github",
    "official_example",
    "maintainer_material",
    "technical_blog",
    "video",
    "web",
    "markdown",
    "text",
    "code",
    "pdf",
    "document",
    "other",
}
SOURCE_AUTHORITIES = {
    "official_api",
    "official_docs",
    "official_release",
    "official_github",
    "maintainer",
    "authoritative",
    "high_quality_blog",
    "community",
    "user_provided",
    "unknown",
}
SOURCE_STATUSES = {
    "current",
    "changed",
    "unavailable",
    "superseded",
    "unknown",
}
SOURCE_ROLES = {"evidence", "teaching"}
SOURCE_SYNC_POLICIES = ld.SOURCE_SYNC_POLICIES
MAX_OPTIMISTIC_RETRIES = 5
SOURCE_INDEX_VERSION = 1
INDEXABLE_LOCAL_TYPES = {"markdown", "text", "code"}
INDEX_EXCLUDED_STATUSES = {"superseded", "unavailable"}
CHUNK_TARGET_CHARACTERS = 1400
CHUNK_MAX_CHARACTERS = 2000
NOTE_SOURCE_ID_PATTERN = re.compile(r"\[(S[0-9]+)\]")
NOTE_SOURCE_ENTRY_PATTERN = re.compile(r"^\s*-\s+\[(S[0-9]+)\](?:\s+|$)")
EVIDENCE_ANCHOR_PATTERN = re.compile(
    r"^\s*-\s+evidence-anchor(?:\s+\[(S[0-9]+)\])?\s*:\s*(.+?)\s*$",
    re.IGNORECASE,
)


def registry_relative_path(topic_id: str) -> str:
    return f"topics/{topic_id}/sources/registry.json"


def index_relative_path(topic_id: str) -> str:
    return f"topics/{topic_id}/sources/index.json"


def validate_topic_id(topic_id: str) -> str:
    if not isinstance(topic_id, str) or not ld.SLUG_PATTERN.fullmatch(topic_id):
        raise ld.LearnDataError(f"Invalid Topic id: {topic_id!r}")
    return topic_id


def require_topic(learn_root: Path, topic_id: str) -> Path:
    validate_topic_id(topic_id)
    state_path = learn_root / "topics" / topic_id / "state.json"
    state = ld.require_object(ld.load_json(state_path), str(state_path))
    if state.get("slug") != topic_id:
        raise ld.LearnDataError(
            f"Topic state slug {state.get('slug')!r} does not match {topic_id!r}"
        )
    return state_path.parent


def normalize_url(raw_url: str) -> str:
    if not isinstance(raw_url, str) or not raw_url.strip():
        raise ld.LearnDataError("Source URL must be non-empty")
    split = urlsplit(raw_url.strip())
    scheme = split.scheme.lower()
    if scheme not in {"http", "https"} or not split.hostname:
        raise ld.LearnDataError("Source URL must use http or https and include a host")
    host = split.hostname.lower()
    try:
        port = split.port
    except ValueError as exc:
        raise ld.LearnDataError(f"Invalid Source URL port: {raw_url!r}") from exc
    if port is not None and not (
        (scheme == "http" and port == 80) or (scheme == "https" and port == 443)
    ):
        host = f"{host}:{port}"
    if split.username or split.password:
        raise ld.LearnDataError("Source URLs must not contain credentials")
    path = split.path or "/"
    if path != "/":
        path = path.rstrip("/") or "/"
    query = urlencode(sorted(parse_qsl(split.query, keep_blank_values=True)), doseq=True)
    return urlunsplit((scheme, host, path, query, ""))


def normalize_relative_path(learn_root: Path, raw_path: str) -> str:
    if not isinstance(raw_path, str) or not raw_path.strip():
        raise ld.LearnDataError("Source relative_path must be non-empty")
    normalized = raw_path.strip().replace("\\", "/")
    while normalized.startswith("./"):
        normalized = normalized[2:]
    if not ld.is_relative_safe_path(learn_root, normalized):
        raise ld.LearnDataError(
            f"Local Source must be a safe path inside .learn: {raw_path!r}"
        )
    return Path(normalized.replace("/", os.sep)).as_posix()


def source_locator_key(learn_root: Path, source: dict[str, Any]) -> str:
    has_url = isinstance(source.get("url"), str) and bool(source["url"].strip())
    has_path = isinstance(source.get("relative_path"), str) and bool(
        source["relative_path"].strip()
    )
    if has_url == has_path:
        raise ld.LearnDataError("Source must contain exactly one of url or relative_path")
    if has_url:
        return f"url:{normalize_url(source['url'])}"
    return f"path:{normalize_relative_path(learn_root, source['relative_path'])}"


def empty_registry(topic_id: str, moment=None) -> dict[str, Any]:
    timestamp = ld.iso_now(moment)
    return {
        "schema_version": SOURCE_SCHEMA_VERSION,
        "topic_id": topic_id,
        "created_at": timestamp,
        "updated_at": timestamp,
        "sources": [],
    }


def load_registry(learn_root: Path, topic_id: str) -> tuple[dict[str, Any] | None, str | None]:
    relative = registry_relative_path(topic_id)
    target = ld.resolve_learn_relative(learn_root, relative, ".json")
    revision = ld.file_revision(target)
    if revision is None:
        return None, None
    return ld.require_object(ld.load_json(target), str(target)), revision


def load_index(learn_root: Path, topic_id: str) -> tuple[dict[str, Any] | None, str | None]:
    relative = index_relative_path(topic_id)
    target = ld.resolve_learn_relative(learn_root, relative, ".json")
    revision = ld.file_revision(target)
    if revision is None:
        return None, None
    return ld.require_object(ld.load_json(target), str(target)), revision


def next_source_id(sources: list[Any]) -> str:
    highest = 0
    for raw_source in sources:
        if not isinstance(raw_source, dict):
            continue
        match = SOURCE_ID_PATTERN.fullmatch(str(raw_source.get("source_id", "")))
        if match:
            highest = max(highest, int(match.group(1)))
    return f"S{highest + 1:03d}"


def normalize_tags(tags: list[str] | None) -> list[str]:
    if not tags:
        return []
    result: list[str] = []
    seen: set[str] = set()
    for raw_tag in tags:
        tag = raw_tag.strip()
        if tag and tag not in seen:
            result.append(tag)
            seen.add(tag)
    return result


def normalize_roles(roles: list[str] | None) -> list[str]:
    if roles is None:
        return ["evidence"]
    result: list[str] = []
    for role in roles:
        if role not in SOURCE_ROLES:
            raise ld.LearnDataError(f"Invalid Source role: {role!r}")
        if role not in result:
            result.append(role)
    if not result:
        raise ld.LearnDataError("Source roles must not be empty when provided")
    return result


def validate_source_record(
    learn_root: Path, source: Any, label: str
) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    if not isinstance(source, dict):
        return [f"{label}: must be an object"], warnings
    source_id = source.get("source_id")
    if not isinstance(source_id, str) or not SOURCE_ID_PATTERN.fullmatch(source_id):
        errors.append(f"{label}: invalid source_id")
    if not isinstance(source.get("title"), str) or not source.get("title", "").strip():
        errors.append(f"{label}: title must be non-empty")
    if source.get("type") not in SOURCE_TYPES:
        errors.append(f"{label}: invalid type")
    if source.get("authority") not in SOURCE_AUTHORITIES:
        errors.append(f"{label}: invalid authority")
    if source.get("status") not in SOURCE_STATUSES:
        errors.append(f"{label}: invalid status")
    sync_policy = source.get("sync_policy")
    if sync_policy not in SOURCE_SYNC_POLICIES:
        errors.append(
            f"{label}: sync_policy must use {sorted(SOURCE_SYNC_POLICIES)}"
        )
    if sync_policy == "tracked" and not isinstance(source.get("relative_path"), str):
        errors.append(f"{label}: tracked Source needs a local relative_path")
    try:
        source_locator_key(learn_root, source)
    except ld.LearnDataError as exc:
        errors.append(f"{label}: {exc}")
    if ld.parse_timestamp(source.get("added_at")) is None:
        errors.append(f"{label}: added_at must be an ISO timestamp with timezone")
    checked_at = source.get("last_checked_at")
    if checked_at is not None and ld.parse_timestamp(checked_at) is None:
        errors.append(f"{label}: last_checked_at must be null or an ISO timestamp with timezone")
    content_hash = source.get("content_hash")
    if content_hash is not None and (
        not isinstance(content_hash, str) or not SHA256_PATTERN.fullmatch(content_hash)
    ):
        errors.append(f"{label}: content_hash must be null or lowercase SHA-256")
    revision = source.get("revision")
    if revision is not None and (
        not isinstance(revision, str) or not revision.strip()
    ):
        errors.append(f"{label}: revision must be null or a non-empty string")
    tags = source.get("tags", [])
    if not isinstance(tags, list) or any(
        not isinstance(tag, str) or not tag.strip() for tag in tags
    ):
        errors.append(f"{label}: tags must be an array of non-empty strings")
    roles = source.get("roles")
    if roles is not None and (
        not isinstance(roles, list)
        or not roles
        or any(role not in SOURCE_ROLES for role in roles)
        or len(set(roles)) != len(roles)
    ):
        errors.append(
            f"{label}: roles must be unique values from {sorted(SOURCE_ROLES)}"
        )
    evidence = source.get("evidence", [])
    if not isinstance(evidence, list):
        errors.append(f"{label}: evidence must be an array")
    else:
        for position, raw_evidence in enumerate(evidence):
            evidence_label = f"{label}:evidence[{position}]"
            if not isinstance(raw_evidence, dict):
                errors.append(f"{evidence_label}: must be an object")
                continue
            anchor = raw_evidence.get("anchor")
            if not isinstance(anchor, str) or not anchor.strip():
                errors.append(f"{evidence_label}: anchor must be non-empty")
            locator = raw_evidence.get("locator")
            if locator is not None and (
                not isinstance(locator, str) or not locator.strip()
            ):
                errors.append(f"{evidence_label}: locator must be null or non-empty")
    for metadata_field in (
        "creator",
        "selected_scope",
        "recommended_segment",
        "reason",
    ):
        metadata_value = source.get(metadata_field)
        if metadata_value is not None and (
            not isinstance(metadata_value, str) or not metadata_value.strip()
        ):
            errors.append(f"{label}: {metadata_field} must be null or non-empty")
    if isinstance(source.get("relative_path"), str):
        try:
            local_path = ld.resolve_learn_relative(learn_root, source["relative_path"])
            if not local_path.is_file():
                warnings.append(f"{label}: local Source file is unavailable")
        except ld.LearnDataError:
            pass
    return errors, warnings


def validate_registry(
    learn_root: Path, topic_id: str, registry: Any
) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    label = registry_relative_path(topic_id)
    if not isinstance(registry, dict):
        return [f"{label}: registry must be an object"], warnings
    if registry.get("schema_version") != SOURCE_SCHEMA_VERSION:
        errors.append(f"{label}: schema_version must be {SOURCE_SCHEMA_VERSION}")
    if registry.get("topic_id") != topic_id:
        errors.append(f"{label}: topic_id must match its Topic directory")
    if ld.parse_timestamp(registry.get("created_at")) is None:
        errors.append(f"{label}: created_at must be an ISO timestamp with timezone")
    if ld.parse_timestamp(registry.get("updated_at")) is None:
        errors.append(f"{label}: updated_at must be an ISO timestamp with timezone")
    sources = registry.get("sources")
    if not isinstance(sources, list):
        return errors + [f"{label}: sources must be an array"], warnings
    ids: set[str] = set()
    locators: set[str] = set()
    for position, source in enumerate(sources):
        source_label = f"{label}:sources[{position}]"
        source_errors, source_warnings = validate_source_record(
            learn_root, source, source_label
        )
        errors.extend(source_errors)
        warnings.extend(source_warnings)
        if not isinstance(source, dict):
            continue
        source_id = source.get("source_id")
        if isinstance(source_id, str):
            if source_id in ids:
                errors.append(f"{source_label}: duplicate source_id {source_id}")
            ids.add(source_id)
        try:
            locator = source_locator_key(learn_root, source)
            if locator in locators:
                errors.append(f"{source_label}: duplicate Source locator")
            locators.add(locator)
        except ld.LearnDataError:
            pass
    return errors, warnings


def validate_index(
    learn_root: Path,
    topic_id: str,
    index: Any,
    registry: dict[str, Any],
) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    label = index_relative_path(topic_id)
    if not isinstance(index, dict):
        return [f"{label}: index must be an object"], warnings
    if index.get("schema_version") != SOURCE_SCHEMA_VERSION:
        errors.append(f"{label}: schema_version must be {SOURCE_SCHEMA_VERSION}")
    if index.get("index_version") != SOURCE_INDEX_VERSION:
        errors.append(f"{label}: index_version must be {SOURCE_INDEX_VERSION}")
    if index.get("topic_id") != topic_id:
        errors.append(f"{label}: topic_id must match its Topic directory")
    if ld.parse_timestamp(index.get("created_at")) is None:
        errors.append(f"{label}: created_at must be an ISO timestamp with timezone")
    if ld.parse_timestamp(index.get("updated_at")) is None:
        errors.append(f"{label}: updated_at must be an ISO timestamp with timezone")
    indexed_sources = index.get("sources")
    if not isinstance(indexed_sources, list):
        return errors + [f"{label}: sources must be an array"], warnings
    registry_ids = {
        source.get("source_id")
        for source in registry.get("sources", [])
        if isinstance(source, dict)
    }
    source_ids: set[str] = set()
    chunk_ids: set[str] = set()
    for position, entry in enumerate(indexed_sources):
        entry_label = f"{label}:sources[{position}]"
        if not isinstance(entry, dict):
            errors.append(f"{entry_label}: must be an object")
            continue
        source_id = entry.get("source_id")
        if source_id not in registry_ids:
            errors.append(f"{entry_label}: source_id is not in the Topic registry")
        if source_id in source_ids:
            errors.append(f"{entry_label}: duplicate source_id {source_id}")
        if isinstance(source_id, str):
            source_ids.add(source_id)
        content_hash = entry.get("content_hash")
        if not isinstance(content_hash, str) or not SHA256_PATTERN.fullmatch(content_hash):
            errors.append(f"{entry_label}: content_hash must be lowercase SHA-256")
        if ld.parse_timestamp(entry.get("indexed_at")) is None:
            errors.append(f"{entry_label}: indexed_at must be an ISO timestamp with timezone")
        chunks = entry.get("chunks")
        if not isinstance(chunks, list):
            errors.append(f"{entry_label}: chunks must be an array")
            continue
        for chunk_position, chunk in enumerate(chunks):
            chunk_label = f"{entry_label}:chunks[{chunk_position}]"
            if not isinstance(chunk, dict):
                errors.append(f"{chunk_label}: must be an object")
                continue
            chunk_id = chunk.get("chunk_id")
            if not isinstance(chunk_id, str) or not chunk_id.startswith(f"{source_id}#C"):
                errors.append(f"{chunk_label}: invalid chunk_id")
            elif chunk_id in chunk_ids:
                errors.append(f"{chunk_label}: duplicate chunk_id {chunk_id}")
            else:
                chunk_ids.add(chunk_id)
            if not isinstance(chunk.get("text"), str) or not chunk.get("text", "").strip():
                errors.append(f"{chunk_label}: text must be non-empty")
            if not isinstance(chunk.get("start_line"), int) or chunk.get("start_line", 0) < 1:
                errors.append(f"{chunk_label}: start_line must be positive")
            if not isinstance(chunk.get("end_line"), int) or chunk.get("end_line", 0) < chunk.get("start_line", 1):
                errors.append(f"{chunk_label}: end_line must not precede start_line")
    return errors, warnings


def chunk_local_text(source_id: str, text: str) -> list[dict[str, Any]]:
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    chunks: list[dict[str, Any]] = []
    start_line: int | None = None
    buffer: list[str] = []

    def flush(end_line: int) -> None:
        nonlocal start_line, buffer
        body = "\n".join(buffer).strip()
        if body and start_line is not None:
            chunks.append(
                {
                    "chunk_id": f"{source_id}#C{len(chunks) + 1:04d}",
                    "start_line": start_line,
                    "end_line": end_line,
                    "text": body,
                }
            )
        start_line = None
        buffer = []

    for line_number, line in enumerate(lines, start=1):
        if start_line is None and line.strip():
            start_line = line_number
        projected = len("\n".join(buffer + [line]))
        if buffer and projected > CHUNK_MAX_CHARACTERS:
            flush(line_number - 1)
            if line.strip():
                start_line = line_number
        buffer.append(line)
        if not line.strip() and len("\n".join(buffer)) >= CHUNK_TARGET_CHARACTERS:
            flush(line_number)
    flush(len(lines))
    return chunks


def index_entry_map(index: dict[str, Any] | None) -> dict[str, dict[str, Any]]:
    if index is None:
        return {}
    result: dict[str, dict[str, Any]] = {}
    for entry in index.get("sources", []):
        if isinstance(entry, dict) and isinstance(entry.get("source_id"), str):
            result[entry["source_id"]] = entry
    return result


def build_source_index(learn_root: Path, topic_id: str) -> dict[str, Any]:
    require_topic(learn_root, topic_id)
    registry_target = ld.resolve_learn_relative(
        learn_root, registry_relative_path(topic_id), ".json"
    )
    index_target = ld.resolve_learn_relative(
        learn_root, index_relative_path(topic_id), ".json"
    )

    for attempt in range(1, MAX_OPTIMISTIC_RETRIES + 1):
        moment = ld.real_now()
        registry, registry_revision = load_registry(learn_root, topic_id)
        if registry is None:
            raise ld.LearnDataError(
                f"Source Registry is not initialized: {registry_relative_path(topic_id)}"
            )
        registry_errors, _ = validate_registry(learn_root, topic_id, registry)
        if registry_errors:
            raise ld.LearnDataError("Invalid Source Registry: " + "; ".join(registry_errors))
        current_index, index_revision = load_index(learn_root, topic_id)
        if current_index is not None:
            index_errors, _ = validate_index(
                learn_root, topic_id, current_index, registry
            )
            if index_errors:
                current_index = None
                index_revision = ld.file_revision(index_target)
        previous_entries = index_entry_map(current_index)
        candidate_registry = copy.deepcopy(registry)
        candidate_entries: list[dict[str, Any]] = []
        rebuilt: list[str] = []
        skipped: list[str] = []
        unavailable: list[str] = []
        metadata_only: list[str] = []

        for source in candidate_registry["sources"]:
            source_id = source["source_id"]
            previous = previous_entries.get(source_id)
            if source.get("status") == "superseded":
                continue
            relative_path = source.get("relative_path")
            if not isinstance(relative_path, str):
                metadata_only.append(source_id)
                continue
            if source.get("type") not in INDEXABLE_LOCAL_TYPES:
                metadata_only.append(source_id)
                continue
            local_path = ld.resolve_learn_relative(learn_root, relative_path)
            if not local_path.is_file():
                source["status"] = "unavailable"
                source["last_checked_at"] = ld.iso_now(moment)
                unavailable.append(source_id)
                continue
            try:
                payload = local_path.read_bytes()
                text = payload.decode("utf-8-sig")
            except (OSError, UnicodeDecodeError):
                source["status"] = "unavailable"
                source["last_checked_at"] = ld.iso_now(moment)
                unavailable.append(source_id)
                continue
            digest = ld.sha256_bytes(payload)
            old_hash = source.get("content_hash")
            source["content_hash"] = digest
            source["last_checked_at"] = ld.iso_now(moment)
            if old_hash is None or source.get("status") == "unavailable":
                source["status"] = "current"
            elif old_hash != digest:
                source["status"] = "changed"
            if previous is not None and previous.get("content_hash") == digest:
                candidate_entries.append(copy.deepcopy(previous))
                skipped.append(source_id)
                continue
            candidate_entries.append(
                {
                    "source_id": source_id,
                    "content_hash": digest,
                    "indexed_at": ld.iso_now(moment),
                    "chunks": chunk_local_text(source_id, text),
                }
            )
            rebuilt.append(source_id)

        candidate_entries.sort(key=lambda entry: int(entry["source_id"][1:]))
        registry_changed = candidate_registry != registry
        if registry_changed:
            candidate_registry["updated_at"] = ld.iso_now(moment)
        candidate_index = {
            "schema_version": SOURCE_SCHEMA_VERSION,
            "index_version": SOURCE_INDEX_VERSION,
            "topic_id": topic_id,
            "created_at": (
                current_index.get("created_at")
                if current_index is not None
                else ld.iso_now(moment)
            ),
            "updated_at": ld.iso_now(moment),
            "sources": candidate_entries,
        }
        index_material_changed = (
            current_index is None
            or {k: v for k, v in current_index.items() if k != "updated_at"}
            != {k: v for k, v in candidate_index.items() if k != "updated_at"}
        )
        if not index_material_changed and current_index is not None:
            candidate_index["updated_at"] = current_index["updated_at"]

        if ld.file_revision(registry_target) != registry_revision:
            if attempt == MAX_OPTIMISTIC_RETRIES:
                raise ld.RevisionConflict("Source Registry kept changing during indexing")
            continue
        if registry_changed:
            try:
                registry_revision = ld.write_json_atomic(
                    registry_target,
                    candidate_registry,
                    expected_revision=registry_revision,
                )
            except ld.RevisionConflict:
                if attempt == MAX_OPTIMISTIC_RETRIES:
                    raise
                continue
        if index_material_changed:
            try:
                written_index_revision = ld.write_json_atomic(
                    index_target,
                    candidate_index,
                    expected_revision=index_revision,
                )
            except ld.RevisionConflict:
                if attempt == MAX_OPTIMISTIC_RETRIES:
                    raise
                continue
        else:
            written_index_revision = index_revision
        return {
            "changed": registry_changed or index_material_changed,
            "registry_changed": registry_changed,
            "index_changed": index_material_changed,
            "rebuilt_source_ids": rebuilt,
            "skipped_source_ids": skipped,
            "unavailable_source_ids": unavailable,
            "metadata_only_source_ids": metadata_only,
            "registry_sha256": registry_revision,
            "index_sha256": written_index_revision,
            "attempts": attempt,
        }
    raise ld.RevisionConflict(f"Unable to build Source index for {topic_id}")


def search_source_index(
    learn_root: Path,
    topic_id: str,
    query: str,
    *,
    limit: int = 8,
    source_ids: set[str] | None = None,
) -> list[dict[str, Any]]:
    if not isinstance(query, str) or not query.strip():
        raise ld.LearnDataError("Source search query must be non-empty")
    registry, _ = load_registry(learn_root, topic_id)
    if registry is None:
        raise ld.LearnDataError("Source Registry is not initialized")
    index, _ = load_index(learn_root, topic_id)
    if index is None:
        raise ld.LearnDataError("Source index is missing; run the index command")
    registry_errors, _ = validate_registry(learn_root, topic_id, registry)
    index_errors, _ = validate_index(learn_root, topic_id, index, registry)
    if registry_errors or index_errors:
        raise ld.LearnDataError(
            "Cannot search invalid Source data: " + "; ".join(registry_errors + index_errors)
        )
    sources = {
        source["source_id"]: source
        for source in registry["sources"]
        if source.get("status") not in INDEX_EXCLUDED_STATUSES
    }
    normalized_query = query.casefold().strip()
    terms = [term for term in re.findall(r"\w+", normalized_query) if term]
    results: list[dict[str, Any]] = []
    for entry in index["sources"]:
        source_id = entry["source_id"]
        if source_id not in sources or (
            source_ids is not None and source_id not in source_ids
        ):
            continue
        source = sources[source_id]
        for chunk in entry["chunks"]:
            haystack = chunk["text"].casefold()
            term_hits = sum(haystack.count(term) for term in terms)
            phrase_hit = normalized_query in haystack
            if not phrase_hit and term_hits == 0:
                continue
            score = (4.0 if phrase_hit else 0.0) + math.log1p(term_hits)
            results.append(
                {
                    "source_id": source_id,
                    "title": source["title"],
                    "status": source["status"],
                    "chunk_id": chunk["chunk_id"],
                    "location": f"lines {chunk['start_line']}-{chunk['end_line']}",
                    "score": round(score, 6),
                    "text": chunk["text"],
                }
            )
    results.sort(
        key=lambda item: (-item["score"], item["source_id"], item["chunk_id"])
    )
    return results[:limit]


def canonical_anchor(text: str) -> str:
    normalized = unicodedata.normalize("NFKC", text).casefold()
    normalized = (
        normalized.replace("\u2018", "'")
        .replace("\u2019", "'")
        .replace("\u201c", '"')
        .replace("\u201d", '"')
        .replace("\u2013", "-")
        .replace("\u2014", "-")
    )
    return re.sub(r"\s+", " ", normalized).strip()


def strip_anchor_delimiters(raw_anchor: str) -> str:
    anchor = raw_anchor.strip()
    pairs = {('"', '"'), ("'", "'"), ("`", "`"), ("\u201c", "\u201d")}
    if len(anchor) >= 2 and (anchor[0], anchor[-1]) in pairs:
        anchor = anchor[1:-1].strip()
    return anchor


def parse_note_source_references(text: str) -> dict[str, Any]:
    _, sections = ld.parse_markdown_sections(text)
    source_sections = [
        section for section in sections if section["title"].strip().casefold() == "sources"
    ]
    errors: list[str] = []
    if len(source_sections) > 1:
        errors.append("Note has multiple Sources sections")
    source_section = source_sections[0] if source_sections else None
    if source_section is None:
        body_text = text
        source_text = ""
    else:
        body_text = text[: source_section["start"]] + text[source_section["subtree_end"] :]
        source_text = source_section["body"]
    body_ids = set(NOTE_SOURCE_ID_PATTERN.findall(body_text))
    all_ids = set(NOTE_SOURCE_ID_PATTERN.findall(text))
    listed_ids: set[str] = set()
    anchors: list[dict[str, str]] = []
    active_source_id: str | None = None
    for line in source_text.splitlines():
        entry = NOTE_SOURCE_ENTRY_PATTERN.match(line)
        if entry:
            active_source_id = entry.group(1)
            listed_ids.add(active_source_id)
            continue
        anchor_match = EVIDENCE_ANCHOR_PATTERN.match(line)
        if anchor_match:
            source_id = anchor_match.group(1) or active_source_id
            anchor = strip_anchor_delimiters(anchor_match.group(2))
            if source_id is None:
                errors.append("evidence-anchor is not associated with a Source ID")
            elif not anchor:
                errors.append(f"{source_id} has an empty evidence-anchor")
            else:
                anchors.append({"source_id": source_id, "anchor": anchor})
    if all_ids and source_section is None:
        errors.append("Note cites Source IDs but has no Sources section")
    for source_id in sorted(body_ids - listed_ids):
        errors.append(f"{source_id} is cited in Note content but missing from Sources section")
    return {
        "all_source_ids": all_ids,
        "body_source_ids": body_ids,
        "listed_source_ids": listed_ids,
        "anchors": anchors,
        "errors": errors,
    }


def note_relative_path(learn_root: Path, topic_id: str, raw_path: str) -> str:
    normalized = normalize_relative_path(learn_root, raw_path)
    parts = Path(normalized.replace("/", os.sep)).parts
    if len(parts) != 4 or parts[:3] != ("topics", topic_id, "notes"):
        raise ld.LearnDataError(
            f"Canonical Note must be topics/{topic_id}/notes/<concept>.md: {raw_path!r}"
        )
    if not normalized.lower().endswith(".md"):
        raise ld.LearnDataError("Canonical Note must be Markdown")
    return normalized


def source_corpus(
    learn_root: Path,
    source: dict[str, Any],
    index_entries: dict[str, dict[str, Any]],
) -> str | None:
    source_id = source["source_id"]
    entry = index_entries.get(source_id)
    if entry is not None:
        return canonical_anchor(
            "\n".join(
                chunk["text"]
                for chunk in entry.get("chunks", [])
                if isinstance(chunk, dict) and isinstance(chunk.get("text"), str)
            )
        )
    relative_path = source.get("relative_path")
    if isinstance(relative_path, str):
        local_path = ld.resolve_learn_relative(learn_root, relative_path)
        try:
            return canonical_anchor(local_path.read_text(encoding="utf-8-sig"))
        except (OSError, UnicodeDecodeError):
            return None
    return None


def verify_note_sources(
    learn_root: Path, topic_id: str, raw_note_path: str
) -> dict[str, Any]:
    require_topic(learn_root, topic_id)
    relative_note = note_relative_path(learn_root, topic_id, raw_note_path)
    note_path = ld.resolve_learn_relative(learn_root, relative_note, ".md")
    try:
        note_text = note_path.read_text(encoding="utf-8-sig")
    except FileNotFoundError as exc:
        raise ld.LearnDataError(f"Note does not exist: {relative_note}") from exc
    except UnicodeDecodeError as exc:
        raise ld.LearnDataError(f"Note must be UTF-8: {relative_note}") from exc
    parsed = parse_note_source_references(note_text)
    errors = list(parsed["errors"])
    unresolved: list[str] = []
    warnings: list[str] = []
    registry, _ = load_registry(learn_root, topic_id)
    if registry is None:
        errors.append(f"Current Topic has no Source Registry: {topic_id}")
        registry = empty_registry(topic_id)
    registry_errors, registry_warnings = validate_registry(
        learn_root, topic_id, registry
    )
    errors.extend(registry_errors)
    warnings.extend(registry_warnings)
    sources = {
        source["source_id"]: source
        for source in registry.get("sources", [])
        if isinstance(source, dict) and isinstance(source.get("source_id"), str)
    }
    index, _ = load_index(learn_root, topic_id)
    index_entries = index_entry_map(index)
    if index is not None and not registry_errors:
        index_errors, index_warnings = validate_index(
            learn_root, topic_id, index, registry
        )
        errors.extend(index_errors)
        warnings.extend(index_warnings)

    cited_ids = set(parsed["all_source_ids"])
    for source_id in sorted(cited_ids):
        source = sources.get(source_id)
        if source is None:
            errors.append(
                f"{source_id} is not registered in current Topic {topic_id}"
            )
            continue
        status = source.get("status")
        if status == "changed":
            unresolved.append(
                f"{source_id} changed; Source Changed must be reviewed before treating the Note as current"
            )
        elif status in {"unknown", "unavailable"}:
            unresolved.append(f"{source_id} freshness is not verified ({status})")
        elif status == "superseded":
            unresolved.append(f"{source_id} is superseded")
        if source.get("last_checked_at") is None:
            unresolved.append(f"{source_id} has never been checked")
        relative_path = source.get("relative_path")
        if isinstance(relative_path, str):
            local_path = ld.resolve_learn_relative(learn_root, relative_path)
            if not local_path.is_file():
                errors.append(f"{source_id} local Source file does not exist")
            elif source.get("content_hash") is not None:
                actual_hash = ld.file_revision(local_path)
                if actual_hash != source.get("content_hash"):
                    unresolved.append(
                        f"{source_id} local content hash changed; rebuild the Source index"
                    )

    anchors = list(parsed["anchors"])
    for source_id in cited_ids:
        source = sources.get(source_id)
        if source is None:
            continue
        for evidence in source.get("evidence", []):
            if isinstance(evidence, dict) and isinstance(evidence.get("anchor"), str):
                anchors.append({"source_id": source_id, "anchor": evidence["anchor"]})
    seen_anchors: set[tuple[str, str]] = set()
    for anchor_record in anchors:
        source_id = anchor_record["source_id"]
        anchor = anchor_record["anchor"]
        identity = (source_id, canonical_anchor(anchor))
        if identity in seen_anchors:
            continue
        seen_anchors.add(identity)
        source = sources.get(source_id)
        if source is None:
            continue
        corpus = source_corpus(learn_root, source, index_entries)
        if corpus is None:
            unresolved.append(
                f"{source_id} evidence-anchor cannot be checked without indexed or readable local text: {anchor!r}"
            )
        elif canonical_anchor(anchor) not in corpus:
            unresolved.append(
                f"{source_id} evidence-anchor was not found in current Source text: {anchor!r}"
            )

    if not cited_ids:
        warnings.append("Note contains no Source IDs; grounding remains unverified")
    problem_source_ids = {
        source_id
        for source_id in cited_ids
        if any(
            message.startswith(f"{source_id} ")
            for message in errors + unresolved
        )
    }
    return {
        "valid": not errors and not unresolved,
        "topic_id": topic_id,
        "note_path": relative_note,
        "cited_source_ids": sorted(cited_ids),
        "verified_source_ids": sorted(
            source_id
            for source_id in cited_ids
            if source_id in sources
            and source_id not in problem_source_ids
            and sources[source_id].get("status") == "current"
            and sources[source_id].get("last_checked_at") is not None
        ),
        "errors": errors,
        "unresolved": unresolved,
        "warnings": warnings,
    }


def register_source(
    learn_root: Path,
    topic_id: str,
    *,
    title: str,
    source_type: str,
    authority: str,
    url: str | None = None,
    relative_path: str | None = None,
    status: str | None = None,
    checked: bool = False,
    content_hash: str | None = None,
    revision: str | None = None,
    version: str | None = None,
    language: str | None = None,
    tags: list[str] | None = None,
    roles: list[str] | None = None,
    creator: str | None = None,
    selected_scope: str | None = None,
    recommended_segment: str | None = None,
    reason: str | None = None,
    sync_policy: str | None = None,
) -> dict[str, Any]:
    require_topic(learn_root, topic_id)
    if not isinstance(title, str) or not title.strip():
        raise ld.LearnDataError("Source title must be non-empty")
    if source_type not in SOURCE_TYPES:
        raise ld.LearnDataError(f"Invalid Source type: {source_type!r}")
    if authority not in SOURCE_AUTHORITIES:
        raise ld.LearnDataError(f"Invalid Source authority: {authority!r}")
    if status is not None and status not in SOURCE_STATUSES:
        raise ld.LearnDataError(f"Invalid Source status: {status!r}")
    if sync_policy is not None and sync_policy not in SOURCE_SYNC_POLICIES:
        raise ld.LearnDataError(f"Invalid Source sync_policy: {sync_policy!r}")
    resolved_status = status if status is not None else ("current" if checked else "unknown")
    if content_hash is not None and not SHA256_PATTERN.fullmatch(content_hash):
        raise ld.LearnDataError("content_hash must be lowercase SHA-256")
    locator_source: dict[str, Any] = {}
    if url is not None:
        locator_source["url"] = normalize_url(url)
    if relative_path is not None:
        locator_source["relative_path"] = normalize_relative_path(
            learn_root, relative_path
        )
    locator = source_locator_key(learn_root, locator_source)
    resolved_sync_policy = sync_policy or ld.default_source_sync_policy(
        {
            **locator_source,
            "type": source_type,
            "authority": authority,
        }
    )
    if resolved_sync_policy == "tracked" and "relative_path" not in locator_source:
        raise ld.LearnDataError("tracked Source sync_policy needs --relative-path")
    target = ld.resolve_learn_relative(
        learn_root, registry_relative_path(topic_id), ".json"
    )

    for attempt in range(1, MAX_OPTIMISTIC_RETRIES + 1):
        moment = ld.real_now()
        current, current_revision = load_registry(learn_root, topic_id)
        registry = copy.deepcopy(current) if current is not None else empty_registry(topic_id, moment)
        errors, _ = validate_registry(learn_root, topic_id, registry)
        if errors:
            raise ld.LearnDataError("Invalid Source Registry: " + "; ".join(errors))
        sources = ld.require_list(registry.get("sources"), "registry.sources")
        source = next(
            (
                raw
                for raw in sources
                if isinstance(raw, dict)
                and source_locator_key(learn_root, raw) == locator
            ),
            None,
        )
        created = source is None
        if source is None:
            source = {
                "source_id": next_source_id(sources),
                "title": title.strip(),
                "type": source_type,
                **locator_source,
                "authority": authority,
                "added_at": ld.iso_now(moment),
                "last_checked_at": ld.iso_now(moment) if checked else None,
                "content_hash": content_hash,
                "revision": revision,
                "status": resolved_status,
                "version": version,
                "language": language,
                "tags": normalize_tags(tags),
                "roles": normalize_roles(roles),
                "creator": creator,
                "selected_scope": selected_scope,
                "recommended_segment": recommended_segment,
                "reason": reason,
                "sync_policy": resolved_sync_policy,
            }
            sources.append(source)
        else:
            before = copy.deepcopy(source)
            source.update(
                {
                    "title": title.strip(),
                    "type": source_type,
                    "authority": authority,
                }
            )
            if status is not None:
                source["status"] = status
            elif checked:
                source["status"] = "current"
            optional_updates = {
                "content_hash": content_hash,
                "revision": revision,
                "version": version,
                "language": language,
                "creator": creator,
                "selected_scope": selected_scope,
                "recommended_segment": recommended_segment,
                "reason": reason,
            }
            for field, value in optional_updates.items():
                if value is not None:
                    source[field] = value
            if tags is not None:
                source["tags"] = normalize_tags(tags)
            if roles is not None:
                source["roles"] = normalize_roles(roles)
            if sync_policy is not None:
                source["sync_policy"] = sync_policy
            else:
                source.setdefault(
                    "sync_policy", ld.default_source_sync_policy(source)
                )
            if checked:
                source["last_checked_at"] = ld.iso_now(moment)
            source.setdefault("last_checked_at", None)
            source.setdefault("added_at", ld.iso_now(moment))
            source.update(locator_source)
            created = False
            if source == before:
                return {
                    "changed": False,
                    "created": False,
                    "source": copy.deepcopy(source),
                    "attempts": attempt,
                }
        registry["schema_version"] = SOURCE_SCHEMA_VERSION
        registry["topic_id"] = topic_id
        registry.setdefault("created_at", ld.iso_now(moment))
        registry["updated_at"] = ld.iso_now(moment)
        errors, _ = validate_registry(learn_root, topic_id, registry)
        if errors:
            raise ld.LearnDataError("Invalid Source Registry candidate: " + "; ".join(errors))
        try:
            written_revision = ld.write_json_atomic(
                target, registry, expected_revision=current_revision
            )
        except ld.RevisionConflict:
            if attempt == MAX_OPTIMISTIC_RETRIES:
                raise
            continue
        return {
            "changed": True,
            "created": created,
            "source": copy.deepcopy(source),
            "registry_sha256": written_revision,
            "attempts": attempt,
        }
    raise ld.RevisionConflict(f"Unable to register Source in {target}")


def command_register(args: argparse.Namespace) -> int:
    learn_root, discovery = ld.discover_learn_root(
        args.learn_root, args.start, args.max_parent_levels
    )
    result = register_source(
        learn_root,
        args.topic,
        title=args.title,
        source_type=args.type,
        authority=args.authority,
        url=args.url,
        relative_path=args.relative_path,
        status=args.status,
        checked=args.checked,
        content_hash=args.content_hash,
        revision=args.revision,
        version=args.version,
        language=args.language,
        tags=args.tag,
        roles=args.role,
        creator=args.creator,
        selected_scope=args.selected_scope,
        recommended_segment=args.recommended_segment,
        reason=args.reason,
        sync_policy=args.sync_policy,
    )
    result.update(
        {
            "learn_root": str(learn_root),
            "discovery": discovery,
            "topic_id": args.topic,
            "registry_path": registry_relative_path(args.topic),
        }
    )
    ld.emit(result)
    return 0


def command_validate(args: argparse.Namespace) -> int:
    learn_root, discovery = ld.discover_learn_root(
        args.learn_root, args.start, args.max_parent_levels
    )
    topic_ids = [args.topic] if args.topic else [
        path.parent.name for path in ld.topic_state_paths(learn_root)
    ]
    errors: list[str] = []
    warnings: list[str] = []
    registries: list[str] = []
    for topic_id in topic_ids:
        require_topic(learn_root, topic_id)
        registry, _ = load_registry(learn_root, topic_id)
        if registry is None:
            errors.append(
                f"{registry_relative_path(topic_id)}: Source Registry is not initialized"
            )
            continue
        registries.append(registry_relative_path(topic_id))
        registry_errors, registry_warnings = validate_registry(
            learn_root, topic_id, registry
        )
        errors.extend(registry_errors)
        warnings.extend(registry_warnings)
        index, _ = load_index(learn_root, topic_id)
        if index is not None and not registry_errors:
            index_errors, index_warnings = validate_index(
                learn_root, topic_id, index, registry
            )
            errors.extend(index_errors)
            warnings.extend(index_warnings)
    ld.emit(
        {
            "valid": not errors,
            "learn_root": str(learn_root),
            "discovery": discovery,
            "registries": registries,
            "errors": errors,
            "warnings": warnings,
        }
    )
    return 0 if not errors else 1


def command_index(args: argparse.Namespace) -> int:
    learn_root, discovery = ld.discover_learn_root(
        args.learn_root, args.start, args.max_parent_levels
    )
    result = build_source_index(learn_root, args.topic)
    result.update(
        {
            "learn_root": str(learn_root),
            "discovery": discovery,
            "topic_id": args.topic,
            "index_path": index_relative_path(args.topic),
        }
    )
    ld.emit(result)
    return 0


def command_search(args: argparse.Namespace) -> int:
    learn_root, discovery = ld.discover_learn_root(
        args.learn_root, args.start, args.max_parent_levels
    )
    source_ids = set(args.source) if args.source else None
    results = search_source_index(
        learn_root,
        args.topic,
        args.query,
        limit=args.limit,
        source_ids=source_ids,
    )
    ld.emit(
        {
            "learn_root": str(learn_root),
            "discovery": discovery,
            "topic_id": args.topic,
            "query": args.query,
            "results": results,
        }
    )
    return 0


def command_verify(args: argparse.Namespace) -> int:
    learn_root, discovery = ld.discover_learn_root(
        args.learn_root, args.start, args.max_parent_levels
    )
    if args.note:
        note_paths = [args.note]
    else:
        notes_root = learn_root / "topics" / args.topic / "notes"
        note_paths = [
            path.relative_to(learn_root).as_posix()
            for path in sorted(notes_root.glob("*.md"))
            if path.is_file()
        ]
    results = [
        verify_note_sources(learn_root, args.topic, note_path)
        for note_path in note_paths
    ]
    valid = all(result["valid"] for result in results)
    ld.emit(
        {
            "valid": valid,
            "learn_root": str(learn_root),
            "discovery": discovery,
            "topic_id": args.topic,
            "notes": results,
        }
    )
    return 0 if valid else 1


def add_discovery_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--learn-root")
    parser.add_argument("--start")
    parser.add_argument(
        "--max-parent-levels", type=int, default=8, choices=range(0, 33)
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    register = subparsers.add_parser("register", help="Register or reuse one Topic Source")
    add_discovery_arguments(register)
    register.add_argument("--topic", required=True)
    register.add_argument("--title", required=True)
    register.add_argument("--type", required=True, choices=sorted(SOURCE_TYPES))
    register.add_argument("--authority", required=True, choices=sorted(SOURCE_AUTHORITIES))
    locator = register.add_mutually_exclusive_group(required=True)
    locator.add_argument("--url")
    locator.add_argument("--relative-path")
    register.add_argument("--status", choices=sorted(SOURCE_STATUSES))
    register.add_argument("--checked", action="store_true")
    register.add_argument("--content-hash")
    register.add_argument("--revision")
    register.add_argument("--version")
    register.add_argument("--language")
    register.add_argument("--creator")
    register.add_argument("--selected-scope")
    register.add_argument("--recommended-segment")
    register.add_argument("--reason")
    register.add_argument(
        "--sync-policy", choices=sorted(SOURCE_SYNC_POLICIES)
    )
    register.add_argument("--tag", action="append")
    register.add_argument(
        "--role",
        action="append",
        choices=sorted(SOURCE_ROLES),
        help="Source purpose; repeat to mark both evidence and teaching",
    )
    register.set_defaults(handler=command_register)

    validate = subparsers.add_parser("validate", help="Validate Topic Source Registries")
    add_discovery_arguments(validate)
    validate.add_argument("--topic")
    validate.set_defaults(handler=command_validate)

    index = subparsers.add_parser(
        "index", help="Incrementally build the rebuildable local Source index"
    )
    add_discovery_arguments(index)
    index.add_argument("--topic", required=True)
    index.set_defaults(handler=command_index)

    search = subparsers.add_parser("search", help="Keyword-search one Topic Source index")
    add_discovery_arguments(search)
    search.add_argument("--topic", required=True)
    search.add_argument("--query", required=True)
    search.add_argument("--source", action="append")
    search.add_argument("--limit", type=int, default=8, choices=range(1, 21))
    search.set_defaults(handler=command_search)

    verify = subparsers.add_parser(
        "verify", help="Verify canonical Note citations against the current Topic Sources"
    )
    add_discovery_arguments(verify)
    verify.add_argument("--topic", required=True)
    verify.add_argument("--note")
    verify.set_defaults(handler=command_verify)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.handler(args))
    except ld.LearnDataError as exc:
        ld.emit({"error": str(exc), "command": args.command})
        return 2


if __name__ == "__main__":
    sys.exit(main())
