"""
Общий клиент для Yandex Wiki API.
Используется и ingestion-лоадером, и вспомогательными sync/discovery-скриптами.
"""

from __future__ import annotations

import os
from typing import Any, Optional

import requests
from dotenv import load_dotenv

load_dotenv()

YANDEX_OAUTH_TOKEN = os.getenv("YANDEX_OAUTH_TOKEN", "")
YANDEX_CLOUD_ORG_ID = os.getenv("YANDEX_CLOUD_ORG_ID") or os.getenv("YANDEX_ORG_ID", "")
YANDEX_WIKI_API_BASE_URL = os.getenv(
    "YANDEX_WIKI_API_BASE_URL",
    "https://api.wiki.yandex.net/v1",
)


class YandexWikiAPIError(RuntimeError):
    """Ошибка вызова Yandex Wiki API."""


def _build_error_message(prefix: str, response: requests.Response) -> str:
    """Собирает более полезное сообщение об ошибке API."""
    details = response.text.strip()
    if len(details) > 500:
        details = details[:500] + "..."
    if details:
        return f"{prefix}: HTTP {response.status_code} | {details}"
    return f"{prefix}: HTTP {response.status_code}"


def is_yandex_wiki_configured() -> bool:
    """Проверяет, заданы ли обязательные параметры авторизации."""
    return bool(
        YANDEX_OAUTH_TOKEN
        and YANDEX_OAUTH_TOKEN != "your_yandex_oauth_token"
        and YANDEX_CLOUD_ORG_ID
        and YANDEX_CLOUD_ORG_ID != "your_org_id"
    )


def get_headers() -> dict[str, str]:
    """Заголовки для запросов к Yandex Wiki API."""
    return {
        "Authorization": f"OAuth {YANDEX_OAUTH_TOKEN}",
        "X-Cloud-Org-Id": YANDEX_CLOUD_ORG_ID,
        "Content-Type": "application/json",
    }


def _request(
    method: str,
    path: str,
    *,
    params: Optional[dict[str, Any]] = None,
    json_body: Optional[dict[str, Any]] = None,
    timeout: int = 30,
) -> requests.Response:
    """Выполняет HTTP-запрос и поднимает доменную ошибку при неуспехе."""
    if not is_yandex_wiki_configured():
        raise YandexWikiAPIError(
            "Yandex Wiki не настроен: заполните YANDEX_OAUTH_TOKEN и YANDEX_CLOUD_ORG_ID."
        )

    url = f"{YANDEX_WIKI_API_BASE_URL.rstrip('/')}/{path.lstrip('/')}"
    try:
        response = requests.request(
            method=method,
            url=url,
            headers=get_headers(),
            params=params,
            json=json_body,
            timeout=timeout,
        )
        response.raise_for_status()
        return response
    except requests.RequestException as exc:
        if exc.response is not None:
            raise YandexWikiAPIError(
                _build_error_message(f"Ошибка Yandex Wiki API ({method} {url})", exc.response)
            ) from exc
        raise YandexWikiAPIError(
            f"Ошибка Yandex Wiki API ({method} {url}): {exc}"
        ) from exc


def get_page_by_slug(slug: str, *, fields: Optional[list[str]] = None) -> Optional[dict[str, Any]]:
    """Возвращает страницу по slug или None, если страницы нет."""
    if not is_yandex_wiki_configured():
        raise YandexWikiAPIError(
            "Yandex Wiki не настроен: заполните YANDEX_OAUTH_TOKEN и YANDEX_CLOUD_ORG_ID."
        )

    params: dict[str, Any] = {"slug": slug}
    if fields:
        params["fields"] = ",".join(fields)

    url = f"{YANDEX_WIKI_API_BASE_URL.rstrip('/')}/pages"
    try:
        response = requests.get(url, headers=get_headers(), params=params, timeout=30)
    except requests.RequestException as exc:
        raise YandexWikiAPIError(
            f"Ошибка Yandex Wiki API (GET {url}): {exc}"
        ) from exc

    if response.status_code == 404:
        return None

    try:
        response.raise_for_status()
    except requests.RequestException as exc:
        if exc.response is not None:
            raise YandexWikiAPIError(
                _build_error_message(f"Ошибка Yandex Wiki API (GET {url})", exc.response)
            ) from exc
        raise YandexWikiAPIError(
            f"Ошибка Yandex Wiki API (GET {url}): {exc}"
        ) from exc

    data = response.json()
    if isinstance(data, list):
        return data[0] if data else None
    return data


def list_pages(
    *,
    fields: Optional[list[str]] = None,
    extra_params: Optional[dict[str, Any]] = None,
) -> list[dict[str, Any]]:
    """Возвращает список страниц. Используется для best-effort section expansion."""
    params: dict[str, Any] = {}
    if fields:
        params["fields"] = ",".join(fields)
    if extra_params:
        params.update(extra_params)

    response = _request("GET", "/pages", params=params)
    data = response.json()
    if isinstance(data, list):
        return data
    for key in ("results", "items", "pages"):
        if isinstance(data.get(key), list):
            return data[key]
    return []


def list_pages_by_prefix(slug_prefix: str, *, fields: Optional[list[str]] = None) -> list[dict[str, Any]]:
    """
    Best-effort поиск всех страниц внутри slug-prefix.
    Yandex Wiki API в разных окружениях ведёт себя по-разному, поэтому используем
    несколько безопасных стратегий и фильтруем результат локально.
    """
    normalized_prefix = slug_prefix.strip().strip("/")
    effective_fields = list(dict.fromkeys(["slug", "title", *(fields or [])]))
    candidate_params = [
        {"slug": normalized_prefix},
        {"slug": f"{normalized_prefix}/"},
        {},
    ]

    seen: set[str] = set()
    matches: list[dict[str, Any]] = []

    for params in candidate_params:
        for page in list_pages(fields=effective_fields, extra_params=params):
            slug = str(page.get("slug", "")).strip().strip("/")
            if not slug or slug in seen:
                continue
            if slug == normalized_prefix or slug.startswith(f"{normalized_prefix}/"):
                matches.append(page)
                seen.add(slug)
        if matches:
            break

    return matches


def create_page(slug: str, title: str, content: str, *, page_type: str = "page") -> dict[str, Any]:
    """Создаёт новую страницу."""
    response = _request(
        "POST",
        "/pages",
        json_body={
            "page_type": page_type,
            "slug": slug,
            "title": title,
            "content": content,
        },
    )
    return response.json()


def update_page(
    page_id: int,
    *,
    title: Optional[str] = None,
    content: Optional[str] = None,
) -> dict[str, Any]:
    """Обновляет существующую страницу по ID."""
    body: dict[str, Any] = {}
    if title is not None:
        body["title"] = title
    if content is not None:
        body["content"] = content

    response = _request("POST", f"/pages/{page_id}", json_body=body)
    return response.json()


def extract_page_content(page: dict[str, Any]) -> str:
    """
    Достаёт текст страницы из API-ответа.
    В большинстве ответов `content` ожидается строкой, но оставляем fallback'и.
    """
    content = page.get("content", "")
    if isinstance(content, str):
        return content
    if isinstance(content, dict):
        for key in ("text", "raw", "content"):
            value = content.get(key)
            if isinstance(value, str):
                return value
    return ""
