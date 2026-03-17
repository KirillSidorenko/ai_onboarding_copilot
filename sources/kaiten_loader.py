"""
Loader для Kaiten API.
Загружает карточки с досок и извлекает текст для индексирования.
"""

import os
from typing import Optional

import requests
from dotenv import load_dotenv

from src.source_registry import load_source_tree, load_source_tree_from_path

load_dotenv()

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

KAITEN_API_TOKEN = os.getenv("KAITEN_API_TOKEN", "")
KAITEN_BASE_URL = os.getenv("KAITEN_BASE_URL", "https://your-workspace.kaiten.ru/api/v1")


def get_headers() -> dict:
    """Заголовки для Kaiten API."""
    return {
        "Authorization": f"Bearer {KAITEN_API_TOKEN}",
        "Content-Type": "application/json",
    }


def fetch_board_cards(board_id: str) -> list[dict]:
    """Получает все карточки с доски Kaiten."""
    url = f"{KAITEN_BASE_URL}/cards"
    try:
        response = requests.get(
            url,
            headers=get_headers(),
            params={"board_id": board_id},
            timeout=30,
        )
        response.raise_for_status()
        data = response.json()
        if isinstance(data, list):
            return data
        if isinstance(data, dict):
            for key in ("results", "items", "cards"):
                if isinstance(data.get(key), list):
                    return data[key]
        return []
    except requests.RequestException as e:
        print(f"  ✗ Ошибка загрузки доски {board_id}: {e}")
        return []


def fetch_board_columns(board_id: str) -> dict[int, str]:
    """Получает колонки доски и возвращает mapping id -> title."""
    url = f"{KAITEN_BASE_URL}/boards/{board_id}/columns"
    try:
        response = requests.get(url, headers=get_headers(), timeout=30)
        response.raise_for_status()
        columns = response.json()
        return {
            column["id"]: column.get("title") or "Без названия"
            for column in columns
        }
    except requests.RequestException as e:
        print(f"  ✗ Ошибка загрузки колонок доски {board_id}: {e}")
        return {}


def fetch_board_title(board_id: str) -> str:
    """Получает название доски для более читаемого лога."""
    url = f"{KAITEN_BASE_URL}/boards/{board_id}"
    try:
        response = requests.get(url, headers=get_headers(), timeout=30)
        response.raise_for_status()
        board = response.json()
        return board.get("title") or str(board_id)
    except requests.RequestException:
        return str(board_id)


def fetch_card_details(card_id: int) -> Optional[dict]:
    """Получает полную карточку, включая description."""
    url = f"{KAITEN_BASE_URL}/cards/{card_id}"
    try:
        response = requests.get(url, headers=get_headers(), timeout=30)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        print(f"  ✗ Ошибка загрузки карточки {card_id}: {e}")
        return None


def card_to_chunk(card: dict, board_id: str, column_titles: dict[int, str]) -> dict:
    """Конвертирует карточку Kaiten в чанк для индексирования."""
    title = card.get("title", "Без названия")
    description = card.get("description", "") or ""

    # Собираем чек-листы, если есть
    checklists = card.get("checklists", [])
    checklist_text = ""
    for checklist in checklists:
        checklist_name = checklist.get("name", "")
        items = checklist.get("items", [])
        if items:
            checklist_text += f"\n{checklist_name}:\n"
            for item in items:
                status = "✓" if item.get("checked") else "☐"
                checklist_text += f"  {status} {item.get('text', '')}\n"

    full_text = f"{title}\n\n{description}"
    if checklist_text:
        full_text += f"\n{checklist_text}"

    # Kaiten URL для карточки
    card_id = card.get("id", "")
    card_url = f"{KAITEN_BASE_URL.replace('/api/v1', '')}/card/{card_id}"

    return {
        "text": full_text.strip(),
        "source_platform": "Kaiten",
        "source_url": card_url,
        "title": title,
        "section": column_titles.get(card.get("column_id"), "Общее"),
    }


def load_kaiten(config_path: Optional[str] = None) -> list[dict]:
    """
    Загружает карточки из Kaiten и возвращает список чанков.
    """
    if config_path is None:
        tree = load_source_tree("active")
    else:
        tree = load_source_tree_from_path(config_path, mode="active")

    kaiten_config = tree.get("kaiten", {})
    if not kaiten_config.get("enabled", False):
        print("Kaiten loader отключён в конфигурации.")
        return []

    if not KAITEN_API_TOKEN or KAITEN_API_TOKEN == "your_kaiten_bearer_token":
        print("Kaiten: API токен не настроен. Пропускаю.")
        return []

    entries = [entry for entry in kaiten_config.get("entries", []) if entry.get("enabled", True)]
    if not entries:
        print("Kaiten: entries не настроены. Пропускаю.")
        return []

    all_chunks = []

    for entry in entries:
        board_id = str(entry.get("board_id", "")).strip()
        if not board_id:
            continue
        board_title = fetch_board_title(board_id)
        print(f"  Загружаю: {board_title}...")
        column_titles = fetch_board_columns(board_id)
        cards = fetch_board_cards(board_id)
        board_chunks = []
        allowed_columns = {str(value) for value in entry.get("column_ids", []) if str(value).strip()}
        for card in cards:
            if card.get("archived"):
                continue
            if allowed_columns and str(card.get("column_id")) not in allowed_columns:
                continue
            full_card = fetch_card_details(card["id"]) or card
            chunk = card_to_chunk(full_card, board_id, column_titles)
            if chunk["text"]:
                board_chunks.append(chunk)

        all_chunks.extend(board_chunks)
        print(f"    → {len(board_chunks)} карточек")

    print(f"Kaiten: загружено {len(all_chunks)} карточек из {len(entries)} досок.")
    return all_chunks


if __name__ == "__main__":
    chunks = load_kaiten()
    for i, chunk in enumerate(chunks):
        print(f"\n--- Chunk {i+1} ---")
        print(f"Платформа: {chunk['source_platform']}")
        print(f"Карточка: {chunk['title']}")
        print(f"Колонка: {chunk['section']}")
        print(f"Текст ({len(chunk['text'])} символов): {chunk['text'][:200]}...")
