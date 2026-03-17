"""
Loader для Google Docs API.
Загружает активные документы и папки Drive, извлекает текст и разбивает на секции по заголовкам.
"""

from __future__ import annotations

import os
from typing import Optional

from sources.google_workspace import get_document, list_google_docs_in_folder
from src.source_registry import load_source_tree, load_source_tree_from_path


def extract_text_from_doc(document: dict) -> list[dict]:
    """
    Извлекает текст из Google Doc и разбивает на секции по заголовкам.
    Возвращает список чанков с метаданными.
    """
    content = document.get("body", {}).get("content", [])
    title = document.get("title", "Без названия")
    doc_id = document.get("documentId", "")

    chunks = []
    current_section = title
    current_text = []

    for element in content:
        paragraph = element.get("paragraph")
        if not paragraph:
            continue

        # Определяем тип параграфа
        style = paragraph.get("paragraphStyle", {}).get("namedStyleType", "")
        text = ""
        for elem in paragraph.get("elements", []):
            text_run = elem.get("textRun")
            if text_run:
                text += text_run.get("content", "")

        text = text.strip()
        if not text:
            continue

        # Если это заголовок Google Docs или markdown-like заголовок — начинаем новую секцию
        is_gdocs_heading = style in ("HEADING_1", "HEADING_2", "HEADING_3")
        is_markdown_heading = text.startswith(("# ", "## ", "### "))

        if is_gdocs_heading or is_markdown_heading:
            # Сохраняем предыдущую секцию
            if current_text:
                chunks.append({
                    "text": "\n".join(current_text),
                    "source_platform": "Google Docs",
                    "source_url": f"https://docs.google.com/document/d/{doc_id}",
                    "title": title,
                    "section": current_section,
                })

            if is_markdown_heading:
                current_section = text.lstrip("#").strip()
            else:
                current_section = text
            current_text = []
        else:
            current_text.append(text)

    # Сохраняем последнюю секцию
    if current_text:
        chunks.append({
            "text": "\n".join(current_text),
            "source_platform": "Google Docs",
            "source_url": f"https://docs.google.com/document/d/{doc_id}",
            "title": title,
            "section": current_section,
        })

    return chunks


PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _load_google_tree(config_path: Optional[str]) -> dict:
    if config_path is None:
        return load_source_tree("active")
    return load_source_tree_from_path(config_path, mode="active")


def _resolve_google_documents(tree: dict) -> list[dict]:
    google_drive = tree.get("google_drive", {})
    if not google_drive.get("enabled", False):
        print("Google Docs loader отключён в конфигурации.")
        return []

    resolved_documents: list[dict] = []
    seen_ids: set[str] = set()

    for entry in google_drive.get("entries", []):
        if not entry.get("enabled", True):
            continue

        if entry.get("kind") == "document":
            doc_id = str(entry.get("id", "")).strip()
            if doc_id and doc_id not in seen_ids:
                resolved_documents.append({
                    "id": doc_id,
                    "title": entry.get("title", doc_id),
                    "url": entry.get("url", ""),
                })
                seen_ids.add(doc_id)
            continue

        if entry.get("kind") == "folder":
            folder_id = str(entry.get("id", "")).strip()
            if not folder_id:
                continue
            try:
                docs = list_google_docs_in_folder(
                    folder_id,
                    include_subfolders=bool(entry.get("include_subfolders", False)),
                )
            except Exception as exc:
                print(f"  ✗ Ошибка чтения папки {entry.get('title', folder_id)}: {exc}")
                continue

            for doc in docs:
                doc_id = str(doc.get("id", "")).strip()
                if not doc_id or doc_id in seen_ids:
                    continue
                resolved_documents.append({
                    "id": doc_id,
                    "title": doc.get("name", doc_id),
                    "url": doc.get("webViewLink", ""),
                })
                seen_ids.add(doc_id)

    return resolved_documents


def load_google_docs(config_path: Optional[str] = None) -> list[dict]:
    """Загружает все активные Google Docs и возвращает список чанков."""
    tree = _load_google_tree(config_path)
    documents = _resolve_google_documents(tree)
    if not documents:
        print("Нет Google Docs для загрузки.")
        return []

    all_chunks = []
    for doc_info in documents:
        doc_id = doc_info["id"]
        print(f"  Загружаю: {doc_info.get('title', doc_id)}...")
        try:
            document = get_document(doc_id)
            chunks = extract_text_from_doc(document)
            all_chunks.extend(chunks)
            print(f"    → {len(chunks)} секций")
        except Exception as exc:
            print(f"    ✗ Ошибка: {exc}")

    print(f"Google Docs: загружено {len(all_chunks)} секций из {len(documents)} документов.")
    return all_chunks


if __name__ == "__main__":
    chunks = load_google_docs()
    for i, chunk in enumerate(chunks):
        print(f"\n--- Chunk {i+1} ---")
        print(f"Платформа: {chunk['source_platform']}")
        print(f"Документ: {chunk['title']}")
        print(f"Секция: {chunk['section']}")
        print(f"Текст ({len(chunk['text'])} символов): {chunk['text'][:200]}...")
