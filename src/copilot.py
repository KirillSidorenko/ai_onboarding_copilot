"""
Ядро RAG pipeline: retrieval → augmented prompt → LLM → parsed response.
"""

import json
import os
import re
import time

from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

from src.retrieval import retrieve, format_context, normalize_query_text, is_definition_query
from src.escalation import should_escalate, format_escalation_message
from src.logger import log_query

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SETTINGS_PATH = os.path.join(PROJECT_ROOT, "config", "settings.json")
PROMPTS_PATH = os.path.join(PROJECT_ROOT, "config", "prompts.md")

with open(SETTINGS_PATH) as f:
    SETTINGS = json.load(f)

# DeepSeek API (OpenAI-compatible)
client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY", ""),
    base_url=os.getenv("DEEPSEEK_BASE_URL", SETTINGS["llm"]["base_url"]),
)

def _load_system_prompt() -> str:
    """Загружает system prompt из config/prompts.md."""
    with open(PROMPTS_PATH, encoding="utf-8") as f:
        content = f.read()

    # Берём содержимое первого fenced code block, если он есть.
    match = re.search(r"```(?:[\w-]+)?\n(.*?)```", content, re.DOTALL)
    prompt = match.group(1).strip() if match else content.strip()

    if "{context}" not in prompt:
        raise ValueError("System prompt must contain the {context} placeholder.")

    return prompt


SYSTEM_PROMPT = _load_system_prompt()


SOURCE_PRIORITY = {
    "Yandex Wiki": 3,
    "Google Docs": 2,
    "Kaiten": 1,
}
SOURCE_SELECTION_MARGIN = 0.08
DEFINITION_GLOSSARY_MARGIN = 0.12


def _request_llm(prompt: str, normalized_question: str):
    """Выполняет LLM-запрос с timeout и ограниченным retry budget."""
    llm_settings = SETTINGS["llm"]
    timeout_seconds = float(llm_settings.get("timeout_seconds", 35))
    retry_budget = max(0, int(llm_settings.get("retry_budget", 2)))
    retry_backoff = float(llm_settings.get("retry_backoff_seconds", 1.5))
    last_error = None

    for attempt in range(retry_budget + 1):
        try:
            return client.chat.completions.create(
                model=llm_settings["model"],
                messages=[
                    {"role": "system", "content": prompt},
                    {"role": "user", "content": normalized_question},
                ],
                temperature=llm_settings["temperature"],
                max_tokens=llm_settings["max_tokens"],
                timeout=timeout_seconds,
            )
        except Exception as exc:
            last_error = exc
            if attempt >= retry_budget:
                break
            time.sleep(retry_backoff * (2 ** attempt))

    raise last_error


def _platform_priority(platform: str) -> int:
    return SOURCE_PRIORITY.get(platform, 0)


def _build_retrieval_source_catalog(retrieval_results: list[dict]) -> tuple[list[dict], dict]:
    """Собирает doc-level каталог retrieval-источников с поддерживающими score."""
    source_catalog = {}
    ordered_sources = []

    for chunk in retrieval_results:
        key = (chunk["source_platform"], chunk["title"])
        if key not in source_catalog:
            source_catalog[key] = {
                "platform": chunk["source_platform"],
                "title": chunk["title"],
                "url": chunk["source_url"],
                "source_type": chunk.get("source_type", "knowledge article"),
                "best_similarity": chunk["similarity_score"],
                "document_score": chunk.get("document_score", chunk["similarity_score"]),
                "chunk_count": 1,
                "definition_match_score": chunk.get("definition_match_score", 0.0),
                "direct_title_match": chunk.get("direct_title_match", False),
            }
            ordered_sources.append(source_catalog[key])
            continue

        source_catalog[key]["best_similarity"] = max(
            source_catalog[key]["best_similarity"],
            chunk["similarity_score"],
        )
        source_catalog[key]["document_score"] = max(
            source_catalog[key]["document_score"],
            chunk.get("document_score", chunk["similarity_score"]),
        )
        source_catalog[key]["chunk_count"] += 1
        source_catalog[key]["definition_match_score"] = max(
            source_catalog[key]["definition_match_score"],
            chunk.get("definition_match_score", 0.0),
        )
        source_catalog[key]["direct_title_match"] = (
            source_catalog[key]["direct_title_match"] or chunk.get("direct_title_match", False)
        )

    return ordered_sources, source_catalog


def _match_retrieval_source(source: dict, ordered_sources: list[dict], source_catalog: dict) -> dict | None:
    platform = source.get("platform", source.get("source_platform", ""))
    title = source.get("title", "")
    if platform and title:
        matched = source_catalog.get((platform, title))
        if matched:
            return matched

    if not title:
        return None

    title_matches = [item for item in ordered_sources if item["title"] == title]
    if len(title_matches) == 1:
        return title_matches[0]

    return None


def _source_rank_score(source: dict, definition_query: bool = False) -> float:
    long_form_bonus = 0.06 if source["platform"] != "Kaiten" else 0.0
    chunk_bonus = min(0.04, 0.02 * max(0, source.get("chunk_count", 1) - 1))
    definition_bonus = 0.0
    if definition_query:
        if source.get("source_type") == "glossary" and source.get("definition_match_score", 0.0) > 0:
            definition_bonus += 0.18
        elif source.get("direct_title_match"):
            definition_bonus += 0.14
        elif source["platform"] == "Kaiten":
            definition_bonus -= 0.08
    return source.get("document_score", source.get("best_similarity", 0.0)) + long_form_bonus + chunk_bonus + definition_bonus


def _serialize_sources(sources: list[dict]) -> list[dict]:
    return [
        {
            "platform": source["platform"],
            "title": source["title"],
            "url": source["url"],
        }
        for source in sources
    ]


def _reconcile_sources(
    question: str,
    raw_sources: list[dict],
    retrieval_results: list[dict],
) -> tuple[list[dict], list[dict], list[dict]]:
    """Делает deterministic source selection поверх retrieval и подсказок LLM."""
    definition_query = is_definition_query(question)
    ordered_sources, source_catalog = _build_retrieval_source_catalog(retrieval_results)
    matched_llm_sources = []
    seen = set()

    for source in raw_sources or []:
        matched = _match_retrieval_source(source, ordered_sources, source_catalog)
        if not matched:
            continue
        key = (matched["platform"], matched["title"])
        if key in seen:
            continue
        matched_llm_sources.append(matched)
        seen.add(key)

    candidate_pool = list(matched_llm_sources) if matched_llm_sources else list(ordered_sources)
    if matched_llm_sources:
        top_llm_score = max(_source_rank_score(source, definition_query) for source in matched_llm_sources)
        for source in ordered_sources:
            key = (source["platform"], source["title"])
            if key in seen:
                continue
            if _source_rank_score(source, definition_query) >= top_llm_score - SOURCE_SELECTION_MARGIN:
                candidate_pool.append(source)
                seen.add(key)

    candidate_pool.sort(
        key=lambda source: (
            _source_rank_score(source, definition_query),
            1 if definition_query and source.get("source_type") == "glossary" and source.get("definition_match_score", 0.0) > 0 else 0,
            1 if definition_query and source.get("source_type") != "glossary" and source.get("direct_title_match") else 0,
            _platform_priority(source["platform"]),
            source.get("best_similarity", 0.0),
        ),
        reverse=True,
    )

    if definition_query:
        glossary_candidates = [source for source in candidate_pool if source.get("source_type") == "glossary"]
        exact_llm_non_glossary = [
            source for source in matched_llm_sources
            if source.get("source_type") != "glossary" and source.get("direct_title_match")
        ]
        if exact_llm_non_glossary and not glossary_candidates:
            preferred_exact = max(
                exact_llm_non_glossary,
                key=lambda source: _source_rank_score(source, definition_query),
            )
            candidate_pool = [
                preferred_exact,
                *[
                    source for source in candidate_pool
                    if (source["platform"], source["title"]) != (preferred_exact["platform"], preferred_exact["title"])
                ],
            ]
        elif glossary_candidates and exact_llm_non_glossary:
            best_glossary = max(
                glossary_candidates,
                key=lambda source: _source_rank_score(source, definition_query),
            )
            preferred_exact = max(
                exact_llm_non_glossary,
                key=lambda source: _source_rank_score(source, definition_query),
            )
            if preferred_exact.get("definition_match_score", 0.0) >= best_glossary.get("definition_match_score", 0.0):
                candidate_pool = [
                    preferred_exact,
                    *[
                        source for source in candidate_pool
                        if (source["platform"], source["title"]) != (preferred_exact["platform"], preferred_exact["title"])
                    ],
                ]

        exact_non_glossary = [
            source for source in candidate_pool
            if source.get("source_type") != "glossary" and source.get("direct_title_match")
        ]
        if glossary_candidates and exact_non_glossary and not exact_llm_non_glossary:
            best_glossary = max(
                glossary_candidates,
                key=lambda source: _source_rank_score(source, definition_query),
            )
            best_exact = max(
                exact_non_glossary,
                key=lambda source: _source_rank_score(source, definition_query),
            )
            if best_exact.get("definition_match_score", 0.0) > best_glossary.get("definition_match_score", 0.0):
                candidate_pool = [
                    best_exact,
                    *[
                        source for source in candidate_pool
                        if (source["platform"], source["title"]) != (best_exact["platform"], best_exact["title"])
                    ],
                ]
        elif glossary_candidates:
            best_glossary = max(
                glossary_candidates,
                key=lambda source: _source_rank_score(source, definition_query),
            )
            best_overall = candidate_pool[0]
            if _source_rank_score(best_glossary, definition_query) >= _source_rank_score(best_overall, definition_query) - DEFINITION_GLOSSARY_MARGIN:
                candidate_pool = [
                    best_glossary,
                    *[
                        source for source in candidate_pool
                        if (source["platform"], source["title"]) != (best_glossary["platform"], best_glossary["title"])
                    ],
                ]

    if not candidate_pool:
        candidate_pool = list(ordered_sources)

    final_sources = _serialize_sources(candidate_pool[:2])
    cited_sources = _serialize_sources(matched_llm_sources)
    retrieval_sources = _serialize_sources(ordered_sources)
    return final_sources, cited_sources, retrieval_sources


def answer(question: str) -> dict:
    """
    Основная функция RAG pipeline.

    1. Retrieve: поиск релевантных чанков
    2. Augment: формирование промпта с контекстом
    3. Generate: вызов DeepSeek V3
    4. Parse: разбор JSON-ответа
    5. Escalate: проверка необходимости эскалации
    6. Log: запись в лог

    Возвращает:
    {
        "answer": str,
        "sources": list[dict],
        "confidence": str,
        "needs_escalation": bool,
        "retrieval_results": list[dict],
    }
    """
    start_time = time.time()

    # 1. Retrieve
    retrieval_results = retrieve(question)
    retrieval_scores = [r["similarity_score"] for r in retrieval_results]
    normalized_question = normalize_query_text(question)

    # 2. Проверяем, есть ли контекст
    if not retrieval_results:
        escalation_msg = format_escalation_message(question)
        processing_time = int((time.time() - start_time) * 1000)

        result = {
            "answer": escalation_msg,
            "sources": [],
            "cited_sources": [],
            "confidence": "low",
            "needs_escalation": True,
            "retrieval_sources": [],
            "retrieval_results": [],
            "processing_time_ms": processing_time,
        }

        log_query(
            question=question,
            answer=escalation_msg,
            confidence="low",
            sources=[],
            needs_escalation=True,
            retrieval_scores=[],
            processing_time_ms=processing_time,
        )

        return result

    # 3. Augment + Generate
    context = format_context(retrieval_results)
    prompt = SYSTEM_PROMPT.replace("{context}", context)

    try:
        response = _request_llm(prompt, normalized_question)

        raw_response = response.choices[0].message.content

        # 4. Parse JSON
        parsed = parse_llm_response(raw_response)

    except Exception as e:
        # Fallback при ошибке API
        parsed = {
            "answer": f"Произошла ошибка при генерации ответа: {str(e)}",
            "sources": [],
            "confidence": "low",
            "needs_escalation": True,
        }

    # 5. Проверяем escalation
    confidence = parsed.get("confidence", "low")
    final_sources, cited_sources, retrieval_sources = _reconcile_sources(
        question,
        parsed.get("sources", []),
        retrieval_results,
    )
    parsed["sources"] = final_sources
    parsed["cited_sources"] = cited_sources
    parsed["retrieval_sources"] = retrieval_sources
    needs_escalation = should_escalate(confidence, retrieval_results)

    if needs_escalation:
        parsed["needs_escalation"] = True

    # Добавляем escalation message если нужно
    if parsed.get("needs_escalation") and confidence == "low":
        parsed["answer"] = format_escalation_message(question, retrieval_results)

    processing_time = int((time.time() - start_time) * 1000)

    # 6. Log
    log_query(
        question=question,
        answer=parsed.get("answer", ""),
        confidence=confidence,
        sources=parsed.get("sources", []),
        needs_escalation=parsed.get("needs_escalation", False),
        retrieval_scores=retrieval_scores,
        processing_time_ms=processing_time,
    )

    return {
        "answer": parsed.get("answer", ""),
        "sources": parsed.get("sources", []),
        "confidence": confidence,
        "needs_escalation": parsed.get("needs_escalation", False),
        "cited_sources": parsed.get("cited_sources", []),
        "retrieval_sources": parsed.get("retrieval_sources", []),
        "retrieval_results": retrieval_results,
        "processing_time_ms": processing_time,
    }


def parse_llm_response(raw: str) -> dict:
    """Парсит JSON-ответ от LLM. Обрабатывает случай markdown-обёртки."""
    # Убираем markdown code block если есть
    text = raw.strip()
    if text.startswith("```json"):
        text = text[7:]
    if text.startswith("```"):
        text = text[3:]
    if text.endswith("```"):
        text = text[:-3]
    text = text.strip()

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        # Если JSON не парсится — возвращаем raw text как ответ
        return {
            "answer": raw,
            "sources": [],
            "confidence": "medium",
            "needs_escalation": False,
        }


if __name__ == "__main__":
    test_questions = [
        "Какой у нас график работы?",
        "Что такое SLA?",
        "Как настроить VPN?",
        "Какой лучший ресторан рядом с офисом?",
    ]

    for q in test_questions:
        print(f"\n{'='*60}")
        print(f"Вопрос: {q}")
        print(f"{'='*60}")
        result = answer(q)
        print(f"Ответ: {result['answer'][:300]}")
        print(f"Confidence: {result['confidence']}")
        print(f"Эскалация: {result['needs_escalation']}")
        print(f"Источники: {result['sources']}")
        print(f"Время: {result.get('processing_time_ms', '?')} мс")
