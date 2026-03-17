"""
Синхронизирует локальные markdown-статьи в Yandex Wiki.

Использование:
    uv run python scripts/sync_yandex_wiki.py --dry-run
    uv run python scripts/sync_yandex_wiki.py
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from sources.yandex_wiki_api import (  # noqa: E402
    YandexWikiAPIError,
    create_page,
    extract_page_content,
    get_page_by_slug,
    update_page,
)

DEFAULT_SOURCE_DIR = PROJECT_ROOT / "kb" / "yandex_wiki"


@dataclass(frozen=True)
class WikiArticle:
    slug: str
    title: str
    content: str
    file_path: Path


def parse_article(file_path: Path, source_dir: Path) -> WikiArticle:
    """Собирает slug, title и body из markdown-файла."""
    raw_text = file_path.read_text(encoding="utf-8").strip()
    if not raw_text:
        raise ValueError(f"Пустой файл статьи: {file_path}")

    lines = raw_text.splitlines()
    first_non_empty = next((line.strip() for line in lines if line.strip()), "")
    if not first_non_empty.startswith("# "):
        raise ValueError(
            f"В статье {file_path} первая непустая строка должна быть H1-заголовком ('# ...')."
        )

    title = first_non_empty[2:].strip()
    title_line_index = next(i for i, line in enumerate(lines) if line.strip() == first_non_empty)
    body_lines = lines[title_line_index + 1 :]
    body = "\n".join(body_lines).strip()
    if not body:
        raise ValueError(f"После заголовка в статье {file_path} нет содержимого.")

    slug = file_path.relative_to(source_dir).with_suffix("").as_posix()
    return WikiArticle(slug=slug, title=title, content=body, file_path=file_path)


def load_articles(source_dir: Path) -> list[WikiArticle]:
    """Загружает все markdown-статьи из директории seed-контента."""
    if not source_dir.exists():
        raise FileNotFoundError(f"Директория со статьями не найдена: {source_dir}")

    articles = []
    for file_path in sorted(source_dir.rglob("*.md")):
        if file_path.name.startswith("_"):
            continue
        articles.append(parse_article(file_path, source_dir))

    if not articles:
        raise ValueError(f"В директории {source_dir} не найдено markdown-статей.")

    return articles


def sync_article(article: WikiArticle, *, dry_run: bool = False) -> str:
    """Создаёт или обновляет страницу в Wiki."""
    existing_page = get_page_by_slug(article.slug, fields=["content"])
    if existing_page is None:
        if dry_run:
            return f"[dry-run] create {article.slug}"
        created = create_page(article.slug, article.title, article.content)
        page_id = created.get("id", "?")
        return f"[created] {article.slug} (id={page_id})"

    page_id = existing_page.get("id")
    remote_title = (existing_page.get("title") or "").strip()
    remote_content = extract_page_content(existing_page).strip()

    if remote_title == article.title and remote_content == article.content:
        return f"[skip] {article.slug} без изменений"

    if dry_run:
        return f"[dry-run] update {article.slug}"

    update_page(page_id, title=article.title, content=article.content)
    return f"[updated] {article.slug} (id={page_id})"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Публикация локального seed-контента в Yandex Wiki."
    )
    parser.add_argument(
        "--source-dir",
        default=str(DEFAULT_SOURCE_DIR),
        help="Путь к директории с markdown-статьями.",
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
        help="Показать, что будет создано или обновлено, без записи в Wiki.",
    )
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    source_dir = Path(args.source_dir).resolve()
    only_slugs = set(args.only)

    try:
        articles = load_articles(source_dir)
        if only_slugs:
            articles = [article for article in articles if article.slug in only_slugs]
            if not articles:
                raise ValueError(
                    "Не найдено статей для указанных slug: "
                    + ", ".join(sorted(only_slugs))
                )

        print(f"Найдено статей: {len(articles)}")
        for article in articles:
            result = sync_article(article, dry_run=args.dry_run)
            print(f"  {result}")
    except (FileNotFoundError, ValueError, YandexWikiAPIError) as exc:
        print(f"Ошибка: {exc}")
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
