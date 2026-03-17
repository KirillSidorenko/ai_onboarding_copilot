"""
Registry helpers for active/draft knowledge source configuration.
"""

from __future__ import annotations

import copy
import json
import os
from datetime import datetime, timezone
from typing import Any


PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE_CONFIG_PATH = os.path.join(PROJECT_ROOT, "sources", "source_config.json")
SOURCE_CONFIG_VERSION = 2


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def _kaiten_workspace_url() -> str:
    base_url = os.getenv("KAITEN_BASE_URL", "").rstrip("/")
    if base_url.endswith("/api/v1"):
        base_url = base_url[:-7]
    return base_url


def build_google_doc_url(document_id: str) -> str:
    return f"https://docs.google.com/document/d/{document_id}"


def build_google_drive_folder_url(folder_id: str) -> str:
    return f"https://drive.google.com/drive/folders/{folder_id}"


def build_kaiten_board_url(board_id: str, space_id: str | None = None) -> str:
    workspace_url = _kaiten_workspace_url()
    if not workspace_url:
        return f"/board/{board_id}" if not space_id else f"/space/{space_id}/board/{board_id}"
    if space_id:
        return f"{workspace_url}/space/{space_id}/board/{board_id}"
    return f"{workspace_url}/board/{board_id}"


def build_yandex_wiki_url(slug: str) -> str:
    return f"https://wiki.yandex.ru/{slug.strip('/')}"


def empty_source_tree() -> dict[str, Any]:
    return {
        "google_drive": {
            "enabled": True,
            "entries": [],
        },
        "kaiten": {
            "enabled": True,
            "space_id": "",
            "entries": [],
        },
        "yandex_wiki": {
            "enabled": True,
            "entries": [],
        },
    }


def default_registry() -> dict[str, Any]:
    active = empty_source_tree()
    now = _utc_now_iso()
    return {
        "version": SOURCE_CONFIG_VERSION,
        "active": active,
        "draft": copy.deepcopy(active),
        "metadata": {
            "created_at": now,
            "updated_at": now,
            "draft_changed_at": now,
            "draft_saved_at": now,
        },
    }


def _entry_id(platform: str, kind: str, identifier: str) -> str:
    return f"{platform}:{kind}:{identifier}"


def _normalize_google_entry(entry: dict[str, Any]) -> dict[str, Any]:
    kind = entry.get("kind", "document")
    identifier = str(entry.get("id", "")).strip()
    normalized = {
        "entry_id": entry.get("entry_id") or _entry_id("google_drive", kind, identifier),
        "kind": kind,
        "id": identifier,
        "title": entry.get("title", "").strip() or identifier,
        "url": entry.get("url", "").strip() or (
            build_google_doc_url(identifier) if kind == "document" else build_google_drive_folder_url(identifier)
        ),
        "enabled": bool(entry.get("enabled", True)),
        "include_subfolders": bool(entry.get("include_subfolders", False)),
    }
    return normalized


def _normalize_kaiten_entry(entry: dict[str, Any], space_id: str) -> dict[str, Any]:
    board_id = str(entry.get("board_id", "")).strip()
    normalized = {
        "entry_id": entry.get("entry_id") or _entry_id("kaiten", "board", board_id),
        "kind": "board",
        "board_id": board_id,
        "title": entry.get("title", "").strip() or board_id,
        "url": entry.get("url", "").strip() or build_kaiten_board_url(board_id, space_id),
        "enabled": bool(entry.get("enabled", True)),
        "column_ids": [str(value) for value in entry.get("column_ids", []) if str(value).strip()],
    }
    return normalized


def _normalize_yandex_entry(entry: dict[str, Any]) -> dict[str, Any]:
    kind = entry.get("kind", "article")
    slug = str(entry.get("slug", "")).strip().strip("/")
    normalized = {
        "entry_id": entry.get("entry_id") or _entry_id("yandex_wiki", kind, slug),
        "kind": kind,
        "slug": slug,
        "title": entry.get("title", "").strip() or slug,
        "url": entry.get("url", "").strip() or build_yandex_wiki_url(slug),
        "enabled": bool(entry.get("enabled", True)),
        "include_descendants": bool(entry.get("include_descendants", kind == "section")),
    }
    return normalized


def _normalize_source_tree(tree: dict[str, Any]) -> dict[str, Any]:
    normalized = empty_source_tree()
    source_tree = tree or {}

    google_drive = source_tree.get("google_drive", {})
    normalized["google_drive"]["enabled"] = bool(google_drive.get("enabled", True))
    normalized["google_drive"]["entries"] = [
        _normalize_google_entry(entry)
        for entry in google_drive.get("entries", [])
        if str(entry.get("id", "")).strip()
    ]

    kaiten = source_tree.get("kaiten", {})
    space_id = str(kaiten.get("space_id", "")).strip()
    normalized["kaiten"]["enabled"] = bool(kaiten.get("enabled", True))
    normalized["kaiten"]["space_id"] = space_id
    normalized["kaiten"]["entries"] = [
        _normalize_kaiten_entry(entry, space_id)
        for entry in kaiten.get("entries", [])
        if str(entry.get("board_id", "")).strip()
    ]

    yandex_wiki = source_tree.get("yandex_wiki", {})
    normalized["yandex_wiki"]["enabled"] = bool(yandex_wiki.get("enabled", True))
    normalized["yandex_wiki"]["entries"] = [
        _normalize_yandex_entry(entry)
        for entry in yandex_wiki.get("entries", [])
        if str(entry.get("slug", "")).strip()
    ]

    return normalized


def _legacy_to_source_tree(config: dict[str, Any]) -> dict[str, Any]:
    tree = empty_source_tree()

    google_docs = config.get("google_docs", {})
    tree["google_drive"]["enabled"] = bool(google_docs.get("enabled", False))
    tree["google_drive"]["entries"] = [
        _normalize_google_entry({
            "kind": "document",
            "id": str(document.get("id", "")).strip(),
            "title": document.get("title", ""),
            "url": document.get("url", "") or build_google_doc_url(str(document.get("id", "")).strip()),
            "enabled": True,
        })
        for document in google_docs.get("documents", [])
        if str(document.get("id", "")).strip()
    ]

    kaiten = config.get("kaiten", {})
    space_id = str(kaiten.get("space_id", "")).strip()
    tree["kaiten"]["enabled"] = bool(kaiten.get("enabled", False))
    tree["kaiten"]["space_id"] = space_id
    tree["kaiten"]["entries"] = [
        _normalize_kaiten_entry({
            "board_id": str(board_id).strip(),
            "title": str(board_id).strip(),
            "url": build_kaiten_board_url(str(board_id).strip(), space_id),
            "enabled": True,
            "column_ids": [],
        }, space_id)
        for board_id in kaiten.get("board_ids", [])
        if str(board_id).strip()
    ]

    yandex_wiki = config.get("yandex_wiki", {})
    tree["yandex_wiki"]["enabled"] = bool(yandex_wiki.get("enabled", False))
    tree["yandex_wiki"]["entries"] = [
        _normalize_yandex_entry({
            "kind": "article",
            "slug": str(slug).strip().strip("/"),
            "title": str(slug).strip().strip("/"),
            "url": build_yandex_wiki_url(str(slug).strip().strip("/")),
            "enabled": True,
            "include_descendants": False,
        })
        for slug in yandex_wiki.get("page_slugs", [])
        if str(slug).strip()
    ]

    return tree


def migrate_legacy_config(config: dict[str, Any]) -> dict[str, Any]:
    active = _legacy_to_source_tree(config)
    migrated_at = _utc_now_iso()
    return {
        "version": SOURCE_CONFIG_VERSION,
        "active": active,
        "draft": copy.deepcopy(active),
        "metadata": {
            "created_at": migrated_at,
            "updated_at": migrated_at,
            "draft_changed_at": migrated_at,
            "draft_saved_at": migrated_at,
            "migrated_from_legacy_at": migrated_at,
        },
    }


def _needs_migration(config: dict[str, Any]) -> bool:
    return config.get("version") != SOURCE_CONFIG_VERSION or "active" not in config or "draft" not in config


def normalize_registry(config: dict[str, Any]) -> dict[str, Any]:
    if _needs_migration(config):
        return migrate_legacy_config(config)

    metadata = copy.deepcopy(config.get("metadata", {}))
    fallback_now: str | None = None

    def ensure_now() -> str:
        nonlocal fallback_now
        if fallback_now is None:
            fallback_now = _utc_now_iso()
        return fallback_now

    created_at = metadata.get("created_at") or ensure_now()
    updated_at = metadata.get("updated_at") or created_at
    draft_changed_at = metadata.get("draft_changed_at") or updated_at
    draft_saved_at = metadata.get("draft_saved_at") or draft_changed_at

    normalized = {
        "version": SOURCE_CONFIG_VERSION,
        "active": _normalize_source_tree(config.get("active", {})),
        "draft": _normalize_source_tree(config.get("draft", config.get("active", {}))),
        "metadata": metadata,
    }
    normalized["metadata"]["created_at"] = created_at
    normalized["metadata"]["updated_at"] = updated_at
    normalized["metadata"]["draft_changed_at"] = draft_changed_at
    normalized["metadata"]["draft_saved_at"] = draft_saved_at
    return normalized


def load_registry(*, persist_if_migrated: bool = True) -> dict[str, Any]:
    if not os.path.exists(SOURCE_CONFIG_PATH):
        registry = default_registry()
        save_registry(registry)
        return registry

    with open(SOURCE_CONFIG_PATH, "r", encoding="utf-8") as config_file:
        raw_config = json.load(config_file)

    normalized = normalize_registry(raw_config)
    if persist_if_migrated and normalized != raw_config:
        save_registry(normalized)
    return normalized


def save_registry(
    registry: dict[str, Any],
    *,
    draft_changed: bool = False,
    draft_saved: bool = False,
) -> None:
    registry_to_save = copy.deepcopy(registry)
    registry_to_save["version"] = SOURCE_CONFIG_VERSION
    metadata = registry_to_save.setdefault("metadata", {})
    now = _utc_now_iso()
    metadata["updated_at"] = now
    metadata.setdefault("created_at", now)
    metadata.setdefault("draft_changed_at", metadata["updated_at"])
    metadata.setdefault("draft_saved_at", metadata["draft_changed_at"])
    if draft_changed:
        metadata["draft_changed_at"] = now
    if draft_saved:
        metadata["draft_saved_at"] = now

    with open(SOURCE_CONFIG_PATH, "w", encoding="utf-8") as config_file:
        json.dump(registry_to_save, config_file, ensure_ascii=False, indent=2)


def load_source_tree(mode: str = "active") -> dict[str, Any]:
    registry = load_registry()
    return copy.deepcopy(registry[mode])


def load_source_tree_from_path(path: str, mode: str = "active") -> dict[str, Any]:
    with open(path, "r", encoding="utf-8") as config_file:
        raw_config = json.load(config_file)

    normalized = normalize_registry(raw_config)
    if mode in normalized:
        return copy.deepcopy(normalized[mode])
    return copy.deepcopy(normalized["active"])


def update_source_tree(mode: str, tree: dict[str, Any]) -> dict[str, Any]:
    registry = load_registry()
    registry[mode] = _normalize_source_tree(tree)
    save_registry(registry)
    return registry


def reset_draft_from_active() -> dict[str, Any]:
    registry = load_registry()
    registry["draft"] = copy.deepcopy(registry["active"])
    save_registry(registry, draft_changed=True)
    return registry


def publish_draft_to_active() -> tuple[dict[str, Any], dict[str, Any]]:
    registry = load_registry()
    previous_active = copy.deepcopy(registry["active"])
    registry["active"] = copy.deepcopy(registry["draft"])
    save_registry(registry, draft_saved=True)
    return registry, previous_active


def restore_active_tree(active_tree: dict[str, Any]) -> dict[str, Any]:
    registry = load_registry()
    registry["active"] = _normalize_source_tree(active_tree)
    save_registry(registry)
    return registry


def validate_source_tree(tree: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    normalized = _normalize_source_tree(tree)

    seen_google: set[str] = set()
    for entry in normalized["google_drive"]["entries"]:
        if entry["entry_id"] in seen_google:
            errors.append(f"Duplicate Google Drive entry: {entry['title']}")
        seen_google.add(entry["entry_id"])

    seen_kaiten: set[str] = set()
    for entry in normalized["kaiten"]["entries"]:
        if entry["entry_id"] in seen_kaiten:
            errors.append(f"Duplicate Kaiten board entry: {entry['title']}")
        seen_kaiten.add(entry["entry_id"])
    if normalized["kaiten"]["enabled"] and normalized["kaiten"]["entries"] and not normalized["kaiten"]["space_id"]:
        errors.append("Kaiten space_id is required when Kaiten sources are configured.")

    seen_wiki: set[str] = set()
    for entry in normalized["yandex_wiki"]["entries"]:
        if entry["entry_id"] in seen_wiki:
            errors.append(f"Duplicate Yandex Wiki entry: {entry['title']}")
        seen_wiki.add(entry["entry_id"])

    return errors


def upsert_draft_entry(platform: str, entry: dict[str, Any]) -> dict[str, Any]:
    registry = load_registry()
    tree = registry["draft"]
    platform_config = tree[platform]

    normalizers = {
        "google_drive": _normalize_google_entry,
        "kaiten": lambda value: _normalize_kaiten_entry(value, tree["kaiten"].get("space_id", "")),
        "yandex_wiki": _normalize_yandex_entry,
    }
    normalized_entry = normalizers[platform](entry)

    entries = platform_config["entries"]
    for index, current in enumerate(entries):
        if current["entry_id"] == normalized_entry["entry_id"]:
            entries[index] = normalized_entry
            break
    else:
        entries.append(normalized_entry)

    save_registry(registry, draft_changed=True)
    return registry


def delete_draft_entry(platform: str, entry_id: str) -> dict[str, Any]:
    registry = load_registry()
    platform_config = registry["draft"][platform]
    platform_config["entries"] = [
        entry for entry in platform_config["entries"]
        if entry.get("entry_id") != entry_id
    ]
    save_registry(registry, draft_changed=True)
    return registry


def set_draft_entry_enabled(platform: str, entry_id: str, enabled: bool) -> dict[str, Any]:
    registry = load_registry()
    for entry in registry["draft"][platform]["entries"]:
        if entry.get("entry_id") == entry_id:
            entry["enabled"] = bool(enabled)
            break
    save_registry(registry, draft_changed=True)
    return registry


def update_draft_platform_settings(platform: str, **updates: Any) -> dict[str, Any]:
    registry = load_registry()
    registry["draft"][platform].update(updates)
    registry["draft"] = _normalize_source_tree(registry["draft"])
    save_registry(registry, draft_changed=True)
    return registry


def mark_draft_saved() -> dict[str, Any]:
    registry = load_registry()
    save_registry(registry, draft_saved=True)
    return load_registry(persist_if_migrated=False)


def export_active_source_snapshot() -> dict[str, Any]:
    registry = load_registry(persist_if_migrated=False)
    return {
        "version": SOURCE_CONFIG_VERSION,
        "exported_mode": "active",
        "active": copy.deepcopy(registry["active"]),
    }


def summarize_source_config(config: dict[str, Any]) -> str:
    if "active" in config:
        tree = config["active"]
    elif "google_drive" in config or "kaiten" in config or "yandex_wiki" in config:
        tree = config
    else:
        tree = _legacy_to_source_tree(config)

    summary = []
    google_drive = tree.get("google_drive", {})
    kaiten = tree.get("kaiten", {})
    yandex_wiki = tree.get("yandex_wiki", {})

    if google_drive.get("enabled"):
        summary.append(f"GDocs:{len(google_drive.get('entries', []))}")
    if kaiten.get("enabled"):
        summary.append(f"Kaiten:{len(kaiten.get('entries', []))}")
    if yandex_wiki.get("enabled"):
        summary.append(f"Wiki:{len(yandex_wiki.get('entries', []))}")
    return ", ".join(summary) if summary else "n/a"
