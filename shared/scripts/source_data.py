#!/usr/bin/env python3
"""Deterministic Source Registry helpers for V0.6.3-alpha .learn topics."""

from __future__ import annotations

import argparse
import copy
import os
import re
import sys
from pathlib import Path
from typing import Any
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

import learning_data as ld


SOURCE_SCHEMA_VERSION = "0.6.3-alpha"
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
MAX_OPTIMISTIC_RETRIES = 5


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


def register_source(
    learn_root: Path,
    topic_id: str,
    *,
    title: str,
    source_type: str,
    authority: str,
    url: str | None = None,
    relative_path: str | None = None,
    status: str = "unknown",
    checked: bool = False,
    content_hash: str | None = None,
    revision: str | None = None,
    version: str | None = None,
    language: str | None = None,
    tags: list[str] | None = None,
) -> dict[str, Any]:
    require_topic(learn_root, topic_id)
    if not isinstance(title, str) or not title.strip():
        raise ld.LearnDataError("Source title must be non-empty")
    if source_type not in SOURCE_TYPES:
        raise ld.LearnDataError(f"Invalid Source type: {source_type!r}")
    if authority not in SOURCE_AUTHORITIES:
        raise ld.LearnDataError(f"Invalid Source authority: {authority!r}")
    if status not in SOURCE_STATUSES:
        raise ld.LearnDataError(f"Invalid Source status: {status!r}")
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
                "status": status,
                "version": version,
                "language": language,
                "tags": normalize_tags(tags),
            }
            sources.append(source)
        else:
            before = copy.deepcopy(source)
            source.update(
                {
                    "title": title.strip(),
                    "type": source_type,
                    "authority": authority,
                    "status": status,
                }
            )
            optional_updates = {
                "content_hash": content_hash,
                "revision": revision,
                "version": version,
                "language": language,
            }
            for field, value in optional_updates.items():
                if value is not None:
                    source[field] = value
            if tags is not None:
                source["tags"] = normalize_tags(tags)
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
            warnings.append(
                f"{registry_relative_path(topic_id)}: Source Registry is not initialized"
            )
            continue
        registries.append(registry_relative_path(topic_id))
        registry_errors, registry_warnings = validate_registry(
            learn_root, topic_id, registry
        )
        errors.extend(registry_errors)
        warnings.extend(registry_warnings)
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
    register.add_argument("--status", choices=sorted(SOURCE_STATUSES), default="unknown")
    register.add_argument("--checked", action="store_true")
    register.add_argument("--content-hash")
    register.add_argument("--revision")
    register.add_argument("--version")
    register.add_argument("--language")
    register.add_argument("--tag", action="append")
    register.set_defaults(handler=command_register)

    validate = subparsers.add_parser("validate", help="Validate Topic Source Registries")
    add_discovery_arguments(validate)
    validate.add_argument("--topic")
    validate.set_defaults(handler=command_validate)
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
