"""
Source URL parsing and discovery helpers for the admin app.
"""

from __future__ import annotations

import os
import re
from urllib.parse import parse_qs, urlparse

import requests
from dotenv import load_dotenv

from sources.google_workspace import (
    GOOGLE_DOC_MIME_TYPE,
    GOOGLE_FOLDER_MIME_TYPE,
    get_document,
    get_drive_file,
    list_google_docs_in_folder,
)
from sources.yandex_wiki_api import get_page_by_slug, list_pages_by_prefix


load_dotenv()

KAITEN_API_TOKEN = os.getenv("KAITEN_API_TOKEN", "")
KAITEN_BASE_URL = os.getenv("KAITEN_BASE_URL", "https://your-workspace.kaiten.ru/api/v1").rstrip("/")


class UnsupportedSourceError(ValueError):
    """Raised when the provided URL or file type is unsupported."""


def _extract_google_path_id(path: str, marker: str) -> str | None:
    match = re.search(rf"{re.escape(marker)}/([a-zA-Z0-9_-]+)", path)
    return match.group(1) if match else None


def _extract_query_id(url: str) -> str | None:
    query = parse_qs(urlparse(url).query)
    values = query.get("id", [])
    if values:
        return values[0]
    return None


def parse_source_url(url: str) -> dict:
    normalized_url = url.strip()
    parsed = urlparse(normalized_url)
    host = parsed.netloc.lower()
    path = parsed.path

    if "docs.google.com" in host and "/document/d/" in path:
        document_id = _extract_google_path_id(path, "/document/d")
        if document_id:
            return {
                "platform": "google_drive",
                "kind": "document",
                "id": document_id,
                "url": normalized_url,
            }

    if "drive.google.com" in host and "/drive/folders/" in path:
        folder_id = _extract_google_path_id(path, "/drive/folders")
        if folder_id:
            return {
                "platform": "google_drive",
                "kind": "folder",
                "id": folder_id,
                "url": normalized_url,
            }

    if "drive.google.com" in host and any(marker in path for marker in ("/file/d/", "/open")):
        file_id = _extract_google_path_id(path, "/file/d") or _extract_query_id(normalized_url)
        if file_id:
            return {
                "platform": "google_drive",
                "kind": "file",
                "id": file_id,
                "url": normalized_url,
            }

    kaiten_match = re.search(r"/board/(\d+)", path)
    if "kaiten" in host and kaiten_match:
        return {
            "platform": "kaiten",
            "kind": "board",
            "id": kaiten_match.group(1),
            "url": normalized_url,
        }

    if host.endswith("wiki.yandex.ru"):
        slug = path.strip().strip("/")
        if slug:
            return {
                "platform": "yandex_wiki",
                "kind": "article",
                "id": slug,
                "url": normalized_url,
            }

    raise UnsupportedSourceError("Ссылка не распознана. Поддерживаются Google Docs/Drive, Kaiten board и Yandex Wiki.")


def _kaiten_headers() -> dict[str, str]:
    return {
        "Authorization": f"Bearer {KAITEN_API_TOKEN}",
        "Content-Type": "application/json",
    }


def _fetch_kaiten_board(board_id: str) -> dict:
    response = requests.get(
        f"{KAITEN_BASE_URL}/boards/{board_id}",
        headers=_kaiten_headers(),
        timeout=30,
    )
    response.raise_for_status()
    return response.json()


def _fetch_kaiten_columns(board_id: str) -> list[dict]:
    response = requests.get(
        f"{KAITEN_BASE_URL}/boards/{board_id}/columns",
        headers=_kaiten_headers(),
        timeout=30,
    )
    response.raise_for_status()
    columns = response.json()
    return [
        {"id": str(column["id"]), "title": column.get("title") or "Без названия"}
        for column in columns
    ]


def _discover_google_source(parsed_url: dict) -> dict:
    if parsed_url["kind"] == "document":
        document = get_document(parsed_url["id"])
        return {
            "platform": "google_drive",
            "kind": "document",
            "entry": {
                "kind": "document",
                "id": parsed_url["id"],
                "title": document.get("title", parsed_url["id"]),
                "url": parsed_url["url"],
                "enabled": True,
                "include_subfolders": False,
            },
            "preview": {},
        }

    if parsed_url["kind"] == "file":
        file_info = get_drive_file(parsed_url["id"])
        mime_type = file_info.get("mimeType", "")
        if mime_type == GOOGLE_DOC_MIME_TYPE:
            document = get_document(parsed_url["id"])
            return {
                "platform": "google_drive",
                "kind": "document",
                "entry": {
                    "kind": "document",
                    "id": parsed_url["id"],
                    "title": document.get("title", file_info.get("name", parsed_url["id"])),
                    "url": file_info.get("webViewLink") or parsed_url["url"],
                    "enabled": True,
                    "include_subfolders": False,
                },
                "preview": {},
            }
        if mime_type == GOOGLE_FOLDER_MIME_TYPE:
            parsed_url = {**parsed_url, "kind": "folder", "url": file_info.get("webViewLink") or parsed_url["url"]}
        else:
            raise UnsupportedSourceError(
                "Поддерживаются только Google Docs и папки Google Drive. Этот файл не будет проиндексирован."
            )

    folder = get_drive_file(parsed_url["id"])
    documents = list_google_docs_in_folder(parsed_url["id"], include_subfolders=False)
    return {
        "platform": "google_drive",
        "kind": "folder",
        "entry": {
            "kind": "folder",
            "id": parsed_url["id"],
            "title": folder.get("name", parsed_url["id"]),
            "url": folder.get("webViewLink") or parsed_url["url"],
            "enabled": True,
            "include_subfolders": False,
        },
        "preview": {
            "document_count": len(documents),
            "documents": [
                {
                    "id": item["id"],
                    "title": item.get("name", item["id"]),
                    "url": item.get("webViewLink", ""),
                }
                for item in documents[:20]
            ],
        },
    }


def _discover_kaiten_source(parsed_url: dict) -> dict:
    if not KAITEN_API_TOKEN or KAITEN_API_TOKEN == "your_kaiten_bearer_token":
        raise UnsupportedSourceError("Kaiten API token не настроен в .env")

    board = _fetch_kaiten_board(parsed_url["id"])
    columns = _fetch_kaiten_columns(parsed_url["id"])
    board_url = parsed_url["url"]

    return {
        "platform": "kaiten",
        "kind": "board",
        "entry": {
            "kind": "board",
            "board_id": str(board.get("id", parsed_url["id"])),
            "title": board.get("title", parsed_url["id"]),
            "url": board_url,
            "enabled": True,
            "column_ids": [],
        },
        "preview": {
            "space_id": str(board.get("space_id", "")),
            "columns": columns,
        },
    }


def _discover_yandex_source(parsed_url: dict) -> dict:
    slug = parsed_url["id"].strip("/")
    page = get_page_by_slug(slug, fields=["title"])
    if not page:
        raise UnsupportedSourceError("Страница Yandex Wiki не найдена.")

    descendants = list_pages_by_prefix(slug, fields=["slug", "title"])
    descendant_count = max(0, len([item for item in descendants if item.get("slug", "").strip("/") != slug]))
    return {
        "platform": "yandex_wiki",
        "kind": "article",
        "entry": {
            "kind": "article",
            "slug": slug,
            "title": page.get("title", slug),
            "url": parsed_url["url"],
            "enabled": True,
            "include_descendants": False,
        },
        "preview": {
            "descendant_count": descendant_count,
        },
    }


def discover_source(url: str) -> dict:
    parsed_url = parse_source_url(url)
    if parsed_url["platform"] == "google_drive":
        return _discover_google_source(parsed_url)
    if parsed_url["platform"] == "kaiten":
        return _discover_kaiten_source(parsed_url)
    if parsed_url["platform"] == "yandex_wiki":
        return _discover_yandex_source(parsed_url)
    raise UnsupportedSourceError("Источник не поддерживается.")

