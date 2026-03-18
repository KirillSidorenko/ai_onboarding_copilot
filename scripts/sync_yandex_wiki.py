"""
Сверяет локальный registry Yandex Wiki с live-страницами в самой Yandex Wiki.

Использование:
    uv run python scripts/sync_yandex_wiki.py --dry-run
    uv run python scripts/sync_yandex_wiki.py
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Iterable

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from sources.yandex_wiki_api import YandexWikiAPIError, get_page_by_slug  # noqa: E402

DEFAULT_CONFIG_PATH = PROJECT_ROOT / "sources" / "source_config.json"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Синхронизирует metadata Yandex Wiki entries в source_config.json с live Yandex Wiki."
    )
    parser.add_argument(
        "--config",
        default=str(DEFAULT_CONFIG_PATH),
        help="Путь к source_config.json.",
    )
    parser.add_argument(
        "--scope",
        choices=("active", "draft", "both"),
        default="both",
        help="Какие секции registry обновлять.",
    )
    parser.add_argument(
        "--only",
        action="append",
        default=[],
        help="Ограничить синхронизацию конкретным slug. Можно указать несколько раз.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Показать изменения без записи в source_config.json.",
    )
    return parser


def load_config(config_path: Path) -> dict:
    if not config_path.exists():
        raise FileNotFoundError(f"Файл конфигурации не найден: {config_path}")
    with config_path.open(encoding="utf-8") as f:
        return json.load(f)


def iter_scope_names(scope: str) -> Iterable[str]:
    if scope == "both":
        return ("active", "draft")
    return (scope,)


def build_page_url(slug: str) -> str:
    return f"https://wiki.yandex.ru/{slug.strip('/')}"


def sync_entry(entry: dict) -> tuple[str, dict | None]:
    slug = str(entry.get("slug", "")).strip().strip("/")
    if not slug:
        raise ValueError("Yandex Wiki entry должен содержать непустой slug.")

    page = get_page_by_slug(slug)
    if page is None:
        return f"[missing] {slug}", None

    remote_slug = str(page.get("slug") or slug).strip().strip("/")
    remote_title = str(page.get("title") or remote_slug).strip()
    updated_entry = dict(entry)
    updated_entry["slug"] = remote_slug
    updated_entry["title"] = remote_title
    updated_entry["url"] = build_page_url(remote_slug)
    updated_entry["entry_id"] = f"yandex_wiki:article:{remote_slug}"

    changed_fields = [
        field
        for field in ("entry_id", "slug", "title", "url")
        if updated_entry.get(field) != entry.get(field)
    ]
    if not changed_fields:
        return f"[ok] {remote_slug} без изменений", updated_entry

    changed_fields_text = ", ".join(changed_fields)
    return f"[update] {remote_slug} ({changed_fields_text})", updated_entry


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    config_path = Path(args.config).resolve()
    only_slugs = {slug.strip().strip("/") for slug in args.only if slug.strip()}

    try:
        config = load_config(config_path)
        total_entries = 0
        updated_entries = 0
        missing_entries = 0

        for scope_name in iter_scope_names(args.scope):
            source_block = config.get(scope_name, {}).get("yandex_wiki", {})
            entries = source_block.get("entries", [])
            print(f"=== {scope_name}: Yandex Wiki entries = {len(entries)} ===")

            for entry in entries:
                slug = str(entry.get("slug", "")).strip().strip("/")
                if only_slugs and slug not in only_slugs:
                    continue
                total_entries += 1

                result, updated_entry = sync_entry(entry)
                print(f"  {result}")

                if updated_entry is None:
                    missing_entries += 1
                    continue

                if updated_entry != entry:
                    updated_entries += 1
                    if not args.dry_run:
                        entry.update(updated_entry)

        if total_entries == 0:
            raise ValueError("Не найдено Yandex Wiki entries для обработки.")

        if not args.dry_run:
            with config_path.open("w", encoding="utf-8") as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
                f.write("\n")
            print(f"\nОбновлён файл: {config_path}")

        print(
            f"\nИтого: entries={total_entries}, updated={updated_entries}, missing={missing_entries}, dry_run={args.dry_run}"
        )
    except (FileNotFoundError, ValueError, YandexWikiAPIError) as exc:
        print(f"Ошибка: {exc}")
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
