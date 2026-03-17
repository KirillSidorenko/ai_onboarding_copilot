"""
Retrieval: поиск релевантных чанков в ChromaDB по запросу пользователя.
"""

import json
import os
import re
import threading

import chromadb
from chromadb.errors import NotFoundError

from src.embedding_utils import encode_queries

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHROMA_DB_PATH = os.path.join(PROJECT_ROOT, "chroma_db")
COLLECTION_NAME = "onboarding_kb"

# Загружаем настройки
SETTINGS_PATH = os.path.join(PROJECT_ROOT, "config", "settings.json")
with open(SETTINGS_PATH) as f:
    SETTINGS = json.load(f)

TOP_K = SETTINGS["retrieval"].get("context_k", SETTINGS["retrieval"].get("top_k", 3))
SIMILARITY_THRESHOLD = SETTINGS["retrieval"]["similarity_threshold"]
CANDIDATE_POOL_SIZE = SETTINGS["retrieval"].get("candidate_pool_size", 24)
MAX_CHUNKS_PER_DOCUMENT = SETTINGS["retrieval"].get("max_chunks_per_document", 2)
LEXICAL_THRESHOLD = 0.45
DOCUMENT_SUPPORT_THRESHOLD = max(LEXICAL_THRESHOLD, SIMILARITY_THRESHOLD + 0.1)
SECTION_INTENT_BONUS = 0.32

SOURCE_PLATFORM_PRIORITY = {
    "Yandex Wiki": 3,
    "Google Docs": 2,
    "Kaiten": 1,
}

TERM_NORMALIZATIONS = {
    "kiten": "kaiten",
    "кайтен": "kaiten",
    "беклог": "backlog",
    "бэклог": "backlog",
    "вебхук": "webhook",
    "ретеншн": "retention",
    "севирити": "severity",
    "эйпиай": "api",
    "апи": "api",
    "чарн": "churn",
    "сла": "sla",
    "цсат": "csat",
    "фрт": "frt",
    "сидипи": "cdp",
}

QUERY_STOPWORDS = {
    "что",
    "такое",
    "значит",
    "означает",
    "расскажи",
    "про",
    "как",
    "какие",
    "какой",
    "какая",
    "какое",
    "в",
    "на",
    "о",
    "об",
    "это",
    "и",
    "или",
    "для",
    "по",
}

SHORT_QUERY_TERMS = {
    "sla",
    "frt",
    "api",
    "cdp",
    "nps",
    "csat",
}

DEFINITION_QUERY_TRIGGERS = (
    "что такое",
    "что значит",
    "что означает",
    "расскажи про",
)

DEFINITION_SECTION_HINTS = (
    "что такое",
    "что значит",
    "глоссар",
    "термин",
)

ACCESS_INTENT_TRIGGERS = (
    "попасть",
    "зайти",
    "войти",
    "доступ",
    "подключ",
    "логин",
)

ENTRY_INTENT_TRIGGERS = (
    "попасть",
    "зайти",
    "войти",
)

ACCESS_HINTS = (
    "доступ",
    "войд",
    "зайд",
    "логин",
    "подключ",
    "перейд",
    "аккаунт",
    "парол",
)

ENTRY_HINTS = (
    "войд",
    "зайд",
    "перейд",
)

ACCESS_SECTION_HINTS = (
    "первые шаги",
    "как подключиться",
    "доступ",
    "как получить доступ",
    "настройка",
)

STRUCTURED_QUERY_TRIGGERS = (
    "какие",
    "какой ритм",
    "в каких случаях",
    "что проверить",
    "что обязательно",
    "что должно",
    "что включает",
    "как понять",
    "этап",
    "шаг",
    "критер",
    "чеклист",
    "красные флаги",
)

STRUCTURED_SECTION_HINTS = (
    "этап",
    "шаг",
    "критер",
    "чеклист",
    "когда",
    "что делает",
    "что должен",
    "что не стоит",
    "красные флаги",
    "контроль качества",
    "минимальный шаблон",
    "обязателен",
)

SECTION_ALIGNMENT_RULES = (
    (("в каких случаях", "когда"), ("когда", "обязател"), 0.24),
    (("что проверить",), ("чеклист", "перед отправ"), 0.18),
    (("этап", "шаг"), ("этап", "шаг"), 0.12),
    (("красные флаги",), ("красные флаги",), 0.12),
)

_collection = None
_COLLECTION_LOCK = threading.Lock()
_RETRIEVE_LOCK = threading.Lock()


def _normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower()).strip()


def normalize_query_text(query: str) -> str:
    normalized = _normalize_text(query)
    for source, target in TERM_NORMALIZATIONS.items():
        normalized = re.sub(rf"\b{re.escape(source)}\b", target, normalized)
    return normalized


def _extract_query_terms(query: str) -> list[str]:
    terms = []
    for term in re.findall(r"[\w-]+", normalize_query_text(query)):
        if term in QUERY_STOPWORDS:
            continue
        if len(term) >= 4 or term in SHORT_QUERY_TERMS or (len(term) == 3 and term.isascii() and term.isalpha()):
            terms.append(term)
    return list(dict.fromkeys(terms))


def is_definition_query(query: str) -> bool:
    normalized_query = normalize_query_text(query)
    if any(trigger in normalized_query for trigger in DEFINITION_QUERY_TRIGGERS):
        return True

    content_terms = [term for term in re.findall(r"[\w-]+", normalized_query) if term not in QUERY_STOPWORDS]
    return len(content_terms) == 1 and bool(_extract_query_terms(query))


def _is_access_intent(query: str) -> bool:
    normalized_query = normalize_query_text(query)
    return any(trigger in normalized_query for trigger in ACCESS_INTENT_TRIGGERS)


def _is_entry_intent(query: str) -> bool:
    normalized_query = normalize_query_text(query)
    return any(trigger in normalized_query for trigger in ENTRY_INTENT_TRIGGERS)


def _is_structured_query(query: str) -> bool:
    normalized_query = normalize_query_text(query)
    return any(trigger in normalized_query for trigger in STRUCTURED_QUERY_TRIGGERS)


def _platform_priority(platform: str) -> int:
    return SOURCE_PLATFORM_PRIORITY.get(platform, 0)


def _infer_source_type(platform: str, title: str, section: str) -> str:
    text = _normalize_text(" ".join([title, section]))
    if platform == "Kaiten":
        return "ticket/card"
    if "глоссар" in text:
        return "glossary"
    if any(term in text for term in ("политик", "стандарт", "регламент", "sla", "severity", "эскалац")):
        return "policy"
    if any(term in text for term in ("гайд", "faq", "настройк", "инструкц")):
        return "guide"
    if any(term in text for term in ("playbook", "handoff", "quality review", "инцидент", "knowledge base", "процедур", "поддержка и развитие")):
        return "playbook"
    return "knowledge article"


def _compute_section_bonus(query: str, title: str, section: str) -> float:
    if not _is_structured_query(query):
        return 0.0

    normalized_query = normalize_query_text(query)
    section_text = _normalize_text(" ".join([title, section]))
    query_terms = _extract_query_terms(query)
    bonus = 0.0

    if any(hint in section_text for hint in STRUCTURED_SECTION_HINTS):
        bonus += 0.04
    if any(term in section_text for term in query_terms):
        bonus += 0.04
    for query_triggers, section_triggers, alignment_bonus in SECTION_ALIGNMENT_RULES:
        if any(trigger in normalized_query for trigger in query_triggers) and any(trigger in section_text for trigger in section_triggers):
            bonus += alignment_bonus

    return min(bonus, SECTION_INTENT_BONUS)


def _terms_match(query_term: str, candidate_term: str) -> bool:
    if query_term == candidate_term:
        return True
    if min(len(query_term), len(candidate_term)) < 5:
        return False
    return query_term[:5] == candidate_term[:5]


def _compute_definition_match_score(query: str, *parts: str) -> float:
    query_terms = _extract_query_terms(query)
    if not query_terms:
        return 0.0

    candidate_terms = re.findall(r"[\w-]+", _normalize_text(" ".join(parts)))
    if not candidate_terms:
        return 0.0

    matched_terms = 0
    for query_term in query_terms:
        if any(_terms_match(query_term, candidate_term) for candidate_term in candidate_terms):
            matched_terms += 1

    return matched_terms / len(query_terms)


def _compute_definition_bonus(
    query: str,
    platform: str,
    source_type: str,
    title: str,
    section: str,
    text: str,
    direct_title_match: bool,
) -> tuple[float, float]:
    if not is_definition_query(query):
        return 0.0, 0.0

    title_section = _normalize_text(" ".join([title, section]))
    title_match_score = _compute_definition_match_score(query, title, section)
    body_match_score = _compute_definition_match_score(query, text)
    has_term_match = title_match_score > 0 or body_match_score > 0
    bonus = 0.0

    if source_type == "glossary" and has_term_match:
        bonus += 0.22
    elif source_type == "ticket/card" and not direct_title_match:
        bonus -= 0.12
    elif platform == "Kaiten" and not direct_title_match:
        bonus -= 0.06

    if any(hint in title_section for hint in DEFINITION_SECTION_HINTS):
        bonus += 0.08

    if title_match_score > 0:
        bonus += min(0.20, 0.10 + 0.10 * title_match_score)
    elif body_match_score > 0:
        bonus += min(0.08, 0.04 + 0.08 * body_match_score)
    elif source_type == "glossary":
        bonus -= 0.06
    elif not any(hint in title_section for hint in DEFINITION_SECTION_HINTS):
        bonus -= 0.04

    return max(-0.15, min(bonus, 0.42)), title_match_score


def _is_direct_title_match(query: str, title: str, section: str) -> bool:
    query_terms = _extract_query_terms(query)
    if not query_terms:
        return False

    title_text = _normalize_text(" ".join([title, section]))
    matched_terms = [term for term in query_terms if term in title_text]
    if len(query_terms) <= 2:
        return len(matched_terms) == len(query_terms)
    return len(matched_terms) >= max(3, len(query_terms) - 1)


def _compute_lexical_score(query: str, title: str, section: str, text: str) -> float:
    query_terms = _extract_query_terms(query)
    if not query_terms:
        return 0.0

    haystack = _normalize_text(" ".join([title, section, text]))
    title_section = _normalize_text(" ".join([title, section]))
    matched_terms = [term for term in query_terms if term in haystack]
    if not matched_terms:
        return 0.0

    score = 0.6 * (len(matched_terms) / len(query_terms))

    if any(term in title_section for term in matched_terms):
        score += 0.15

    if _is_access_intent(query):
        if any(hint in haystack for hint in ACCESS_HINTS):
            score += 0.15
        if any(hint in _normalize_text(section) for hint in ACCESS_SECTION_HINTS):
            score += 0.20
        if _is_entry_intent(query) and any(hint in haystack for hint in ENTRY_HINTS):
            score += 0.20

    return min(score, 0.95)


def _score_and_filter_chunks(query: str, combined: dict) -> list[dict]:
    ranked = []
    for item in combined.values():
        base_score = max(item["vector_score"], item["lexical_score"])
        section_bonus = _compute_section_bonus(query, item["title"], item["section"])
        source_type = _infer_source_type(
            item["source_platform"],
            item["title"],
            item["section"],
        )
        direct_title_match = _is_direct_title_match(
            query,
            item["title"],
            item["section"],
        )
        definition_bonus, definition_match_score = _compute_definition_bonus(
            query=query,
            platform=item["source_platform"],
            source_type=source_type,
            title=item["title"],
            section=item["section"],
            text=item["text"],
            direct_title_match=direct_title_match,
        )
        effective_score = min(base_score + section_bonus + definition_bonus, 0.99)

        if item["vector_score"] < SIMILARITY_THRESHOLD and item["lexical_score"] < LEXICAL_THRESHOLD:
            title_section = _normalize_text(" ".join([item["title"], item["section"]]))
            if not (
                is_definition_query(query)
                and definition_match_score > 0
                and (
                    source_type == "glossary"
                    or any(hint in title_section for hint in DEFINITION_SECTION_HINTS)
                )
            ):
                continue

        ranked.append({
            "text": item["text"],
            "source_platform": item["source_platform"],
            "source_url": item["source_url"],
            "title": item["title"],
            "section": item["section"],
            "source_type": source_type,
            "direct_title_match": direct_title_match,
            "definition_match_score": round(definition_match_score, 4),
            "similarity_score": round(effective_score, 4),
            "_base_score": round(base_score, 4),
            "_vector_score": round(item["vector_score"], 4),
            "_lexical_score": round(item["lexical_score"], 4),
        })

    return ranked


def _compute_document_score(chunks: list[dict], query: str | None = None) -> float:
    best_score = max(chunk["similarity_score"] for chunk in chunks)
    support_chunks = [chunk for chunk in chunks if chunk["similarity_score"] >= DOCUMENT_SUPPORT_THRESHOLD]
    support_count = len(support_chunks)
    section_count = len({chunk["section"] for chunk in support_chunks if chunk["section"]})

    support_bonus = min(0.12, 0.03 * max(0, support_count - 1))
    diversity_bonus = min(0.08, 0.02 * max(0, section_count - 1))
    definition_bonus = 0.0
    if query and is_definition_query(query):
        if any(
            chunk["source_type"] == "glossary" and chunk.get("definition_match_score", 0.0) > 0
            for chunk in chunks
        ):
            definition_bonus += 0.08
        definition_bonus += min(0.08, max(chunk.get("definition_match_score", 0.0) for chunk in chunks) * 0.08)

    return round(min(best_score + support_bonus + diversity_bonus + definition_bonus, 0.99), 4)


def _select_context_chunks(query: str, chunks: list[dict], top_k: int) -> list[dict]:
    definition_query = is_definition_query(query)
    documents = {}
    for chunk in chunks:
        key = (chunk["source_platform"], chunk["title"])
        documents.setdefault(key, []).append(chunk)

    ranked_docs = []
    for key, doc_chunks in documents.items():
        doc_chunks.sort(
            key=lambda item: (
                item["similarity_score"],
                item.get("definition_match_score", 0.0),
                item["_lexical_score"],
                item["_vector_score"],
            ),
            reverse=True,
        )
        document_score = _compute_document_score(doc_chunks, query)
        ranked_docs.append({
            "key": key,
            "document_score": document_score,
            "platform_priority": _platform_priority(doc_chunks[0]["source_platform"]),
            "direct_title_match": any(chunk["direct_title_match"] for chunk in doc_chunks),
            "source_type": doc_chunks[0]["source_type"],
            "definition_match_score": max(chunk.get("definition_match_score", 0.0) for chunk in doc_chunks),
            "chunks": doc_chunks,
        })

    ranked_docs.sort(
        key=lambda item: (
            1 if definition_query and item["source_type"] == "glossary" and item["definition_match_score"] > 0 else 0,
            1 if definition_query and item["source_type"] != "glossary" and item["direct_title_match"] else 0,
            item["definition_match_score"] if definition_query else 0.0,
            item["document_score"],
            item["chunks"][0]["similarity_score"],
            item["platform_priority"],
        ),
        reverse=True,
    )

    if not definition_query and ranked_docs and ranked_docs[0]["chunks"][0]["source_platform"] != "Kaiten":
        ranked_docs = [
            *[
                doc for doc in ranked_docs
                if doc["chunks"][0]["source_platform"] != "Kaiten" or doc["direct_title_match"]
            ],
            *[
                doc for doc in ranked_docs
                if doc["chunks"][0]["source_platform"] == "Kaiten" and not doc["direct_title_match"]
            ],
        ]

    selected = []
    selected_keys = []
    primary_doc_limit = top_k if definition_query else min(top_k, 3)

    for ranked_doc in ranked_docs:
        best_chunk = dict(ranked_doc["chunks"][0])
        best_chunk["document_score"] = ranked_doc["document_score"]
        selected.append(best_chunk)
        selected_keys.append(ranked_doc["key"])
        if len(selected) >= primary_doc_limit:
            break

    if not definition_query and len(selected) < top_k:
        selected_doc_map = {doc["key"]: doc for doc in ranked_docs if doc["key"] in selected_keys}
        for chunk_index in range(1, MAX_CHUNKS_PER_DOCUMENT):
            for key in selected_keys:
                doc = selected_doc_map[key]
                if len(doc["chunks"]) <= chunk_index:
                    continue
                chunk = dict(doc["chunks"][chunk_index])
                chunk["document_score"] = doc["document_score"]
                selected.append(chunk)
                if len(selected) >= top_k:
                    break
            if len(selected) >= top_k:
                break

    if len(selected) < top_k:
        for ranked_doc in ranked_docs:
            if ranked_doc["key"] in selected_keys:
                continue
            chunk = dict(ranked_doc["chunks"][0])
            chunk["document_score"] = ranked_doc["document_score"]
            selected.append(chunk)
            if len(selected) >= top_k:
                break

    if definition_query and len(selected) < top_k:
        selected_doc_map = {doc["key"]: doc for doc in ranked_docs if doc["key"] in selected_keys}
        for chunk_index in range(1, MAX_CHUNKS_PER_DOCUMENT):
            for key in selected_keys:
                doc = selected_doc_map[key]
                if len(doc["chunks"]) <= chunk_index:
                    continue
                chunk = dict(doc["chunks"][chunk_index])
                chunk["document_score"] = doc["document_score"]
                selected.append(chunk)
                if len(selected) >= top_k:
                    break
            if len(selected) >= top_k:
                break

    for item in selected:
        item.pop("_base_score", None)
        item.pop("_vector_score", None)
        item.pop("_lexical_score", None)

    return selected[:top_k]


def _build_hybrid_results(query: str, top_k: int, vector_results: dict, snapshot: dict) -> list[dict]:
    """Комбинирует vector search с lexical/doc-aware reranking."""
    combined = {}
    for doc_id, doc, metadata in zip(snapshot["ids"], snapshot["documents"], snapshot["metadatas"]):
        lexical_score = _compute_lexical_score(
            query=query,
            title=metadata.get("title", ""),
            section=metadata.get("section", ""),
            text=doc,
        )
        combined[doc_id] = {
            "text": doc,
            "source_platform": metadata.get("source_platform", ""),
            "source_url": metadata.get("source_url", ""),
            "title": metadata.get("title", ""),
            "section": metadata.get("section", ""),
            "vector_score": 0.0,
            "lexical_score": lexical_score,
        }

    for doc_id, doc, metadata, distance in zip(
        vector_results["ids"][0],
        vector_results["documents"][0],
        vector_results["metadatas"][0],
        vector_results["distances"][0],
    ):
        item = combined[doc_id]
        item["text"] = doc
        item["source_platform"] = metadata.get("source_platform", "")
        item["source_url"] = metadata.get("source_url", "")
        item["title"] = metadata.get("title", "")
        item["section"] = metadata.get("section", "")
        item["vector_score"] = max(item["vector_score"], 1 - distance)

    ranked_chunks = _score_and_filter_chunks(query, combined)
    return _select_context_chunks(query, ranked_chunks, top_k)


def get_collection(force_refresh: bool = False):
    """Lazy-подключение к ChromaDB коллекции."""
    global _collection
    if force_refresh:
        reset_collection_cache()

    if _collection is not None:
        return _collection

    with _COLLECTION_LOCK:
        if _collection is None:
            client = chromadb.PersistentClient(path=CHROMA_DB_PATH)
            _collection = client.get_collection(name=COLLECTION_NAME)
    return _collection


def reset_collection_cache() -> None:
    """Сбрасывает cached-handle на коллекцию после re-index/swap."""
    global _collection
    with _COLLECTION_LOCK:
        _collection = None


def _with_collection_retry(operation):
    """
    Повторяет операцию один раз, если cached collection устарела после swap.
    """
    last_error = None
    for attempt in range(2):
        collection = get_collection(force_refresh=attempt > 0)
        try:
            return operation(collection)
        except NotFoundError as exc:
            last_error = exc
            reset_collection_cache()
    raise last_error


def retrieve(query: str, top_k: int = None) -> list[dict]:
    """
    Ищет top-k релевантных чанков по запросу.

    Возвращает список:
    [
        {
            "text": str,
            "source_platform": str,
            "source_url": str,
            "title": str,
            "section": str,
            "similarity_score": float,
        }
    ]
    """
    with _RETRIEVE_LOCK:
        if top_k is None:
            top_k = TOP_K

        # Создаём embedding для запроса
        normalized_query = normalize_query_text(query)
        query_embedding = encode_queries([normalized_query]).tolist()

        def _query_collection(collection):
            collection_count = collection.count()
            results = collection.query(
                query_embeddings=query_embedding,
                n_results=min(CANDIDATE_POOL_SIZE, collection_count),
                include=["documents", "metadatas", "distances"],
            )
            snapshot = collection.get(include=["documents", "metadatas"])
            return results, snapshot

        results, snapshot = _with_collection_retry(_query_collection)
        return _build_hybrid_results(query, top_k, results, snapshot)


def format_context(chunks: list[dict]) -> str:
    """Форматирует чанки в текстовый контекст для LLM."""
    if not chunks:
        return "Контекст не найден."

    context_parts = []
    for i, chunk in enumerate(chunks, 1):
        context_parts.append(
            f"[Источник {i}]\n"
            f"Тип: {chunk.get('source_type', 'knowledge article')}\n"
            f"Платформа: {chunk['source_platform']}\n"
            f"Документ: {chunk['title']}\n"
            f"Секция: {chunk['section']}\n"
            f"URL: {chunk['source_url']}\n"
            f"{chunk['text']}"
        )

    return "\n\n---\n\n".join(context_parts)


if __name__ == "__main__":
    # Тестовые запросы
    test_queries = [
        "Какой у нас график работы?",
        "Что такое SLA?",
        "Как настроить VPN?",
        "Как оформить отпуск?",
        "Какой лучший ресторан рядом?",
    ]

    print("=== Тест retrieval ===\n")
    for query in test_queries:
        print(f"Запрос: {query}")
        results = retrieve(query)
        if results:
            for r in results:
                print(f"  [{r['similarity_score']:.3f}] {r['title']} → {r['section']}")
        else:
            print("  Ничего не найдено (ниже порога).")
        print()
