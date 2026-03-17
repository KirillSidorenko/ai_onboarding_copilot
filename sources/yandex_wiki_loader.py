"""
Loader для Yandex Wiki API (Yandex 360 for Business).
Загружает вики-страницы и извлекает текст для индексирования.
"""

import os
from typing import Optional

from sources.yandex_wiki_api import (
    YandexWikiAPIError,
    extract_page_content,
    get_page_by_slug,
    is_yandex_wiki_configured,
    list_pages_by_prefix,
)
from src.source_registry import load_source_tree, load_source_tree_from_path

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def fetch_wiki_page(slug: str) -> Optional[dict]:
    """Получает содержимое вики-страницы по slug."""
    try:
        return get_page_by_slug(slug, fields=["content"])
    except YandexWikiAPIError as exc:
        print(f"  ✗ Ошибка загрузки страницы {slug}: {exc}")
        return None


def page_to_chunks(page: dict, slug: str) -> list[dict]:
    """
    Конвертирует вики-страницу в список чанков.
    Разбивает по заголовкам (## в markdown).
    """
    title = page.get("title", slug)
    body = extract_page_content(page).strip()

    if not body:
        return []

    # Разбиваем по заголовкам второго уровня
    sections = []
    current_section = title
    current_text = []

    for line in body.split("\n"):
        if line.startswith("## "):
            if current_text:
                sections.append({
                    "text": "\n".join(current_text).strip(),
                    "source_platform": "Yandex Wiki",
                    "source_url": f"https://wiki.yandex.ru/{slug}",
                    "title": title,
                    "section": current_section,
                })
            current_section = line.lstrip("# ").strip()
            current_text = []
        elif line.startswith("### "):
            # H3 — добавляем как часть текущей секции
            current_text.append(line.lstrip("# ").strip())
        else:
            if line.strip():
                current_text.append(line.strip())

    # Последняя секция
    if current_text:
        sections.append({
            "text": "\n".join(current_text).strip(),
            "source_platform": "Yandex Wiki",
            "source_url": f"https://wiki.yandex.ru/{slug}",
            "title": title,
            "section": current_section,
        })

    return sections


def load_yandex_wiki(config_path: Optional[str] = None) -> list[dict]:
    """
    Загружает страницы из Yandex Wiki и возвращает список чанков.
    """
    if config_path is None:
        tree = load_source_tree("active")
    else:
        tree = load_source_tree_from_path(config_path, mode="active")

    wiki_config = tree.get("yandex_wiki", {})
    if not wiki_config.get("enabled", False):
        print("Yandex Wiki loader отключён в конфигурации.")
        return []

    if not is_yandex_wiki_configured():
        print("Yandex Wiki: OAuth токен не настроен. Пропускаю.")
        return []

    entries = [entry for entry in wiki_config.get("entries", []) if entry.get("enabled", True)]
    all_chunks = []
    seen_slugs: set[str] = set()

    for entry in entries:
        slugs: list[str] = []
        slug = str(entry.get("slug", "")).strip().strip("/")
        if not slug:
            continue

        if entry.get("kind") == "section" or entry.get("include_descendants", False):
            try:
                pages = list_pages_by_prefix(slug, fields=["slug", "title"])
            except YandexWikiAPIError as exc:
                print(f"  ✗ Ошибка раскрытия раздела {slug}: {exc}")
                pages = []
            slugs.extend(
                page_slug for page_slug in [
                    str(page.get("slug", "")).strip().strip("/")
                    for page in pages
                ]
                if page_slug
            )
        if not slugs:
            slugs = [slug]

        for page_slug in slugs:
            if page_slug in seen_slugs:
                continue
            print(f"  Загружаю страницу: {page_slug}...")
            page = fetch_wiki_page(page_slug)
            if page:
                chunks = page_to_chunks(page, page_slug)
                all_chunks.extend(chunks)
                seen_slugs.add(page_slug)
                print(f"    → {len(chunks)} секций")

    print(f"Yandex Wiki: загружено {len(all_chunks)} секций из {len(seen_slugs)} страниц.")
    return all_chunks


if __name__ == "__main__":
    chunks = load_yandex_wiki()
    for i, chunk in enumerate(chunks):
        print(f"\n--- Chunk {i+1} ---")
        print(f"Платформа: {chunk['source_platform']}")
        print(f"Страница: {chunk['title']}")
        print(f"Секция: {chunk['section']}")
        print(f"Текст ({len(chunk['text'])} символов): {chunk['text'][:200]}...")
