"""
Автоматический прогон evaluation set и подсчёт метрик.

Использование:
    python -m eval.eval_runner
"""

import csv
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
import os
import re
import shutil
import time
from datetime import datetime

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_TEST_FILE = os.path.join(PROJECT_ROOT, "eval", "test_questions.csv")
REGRESSION_FILE = os.path.join(PROJECT_ROOT, "eval", "regression_questions.csv")
TEST_FILE = os.getenv("EVAL_TEST_FILE", DEFAULT_TEST_FILE)
RESULTS_FILE = os.path.join(PROJECT_ROOT, "eval", "eval_results.csv")
REPORT_FILE = os.path.join(PROJECT_ROOT, "eval", "eval_report.md")
RUNS_DIR = os.path.join(PROJECT_ROOT, "eval", "runs")
SETTINGS_PATH = os.path.join(PROJECT_ROOT, "config", "settings.json")
SOURCE_CONFIG_PATH = os.path.join(PROJECT_ROOT, "sources", "source_config.json")

with open(SETTINGS_PATH, "r", encoding="utf-8") as f:
    SETTINGS = json.load(f)

DEFAULT_EVAL_WORKERS = int(os.getenv("EVAL_WORKERS", "4"))


def load_question_file(path: str) -> list[dict]:
    """Загружает произвольный тестовый набор из CSV."""
    questions = []
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            questions.append({
                "question": row["question"],
                "expected_source_doc": row["expected_source_doc"],
                "expected_answer_contains": row["expected_answer_contains"],
                "expected_escalation": row["expected_escalation"].lower() == "true",
                "category": row["category"],
            })
    return questions


def load_test_questions() -> list[dict]:
    return load_question_file(TEST_FILE)


def slugify(value: str) -> str:
    """Делает безопасный slug для имени файла."""
    normalized = re.sub(r"[^a-zA-Z0-9._-]+", "-", value.strip())
    return normalized.strip("-") or "run"


def sha256_file(path: str) -> str:
    """Считает SHA-256 файла для воспроизводимости эксперимента."""
    hasher = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def save_run_metadata(run_id: str) -> dict:
    """Архивирует конфиг эксперимента и тестовый набор рядом с eval-результатами."""
    from src.source_registry import export_active_source_snapshot

    os.makedirs(RUNS_DIR, exist_ok=True)
    embedding_slug = slugify(SETTINGS["embedding"]["model"])

    snapshot_paths = {
        "settings": os.path.join(RUNS_DIR, f"settings_{run_id}_{embedding_slug}.json"),
        "source_config": os.path.join(RUNS_DIR, f"source_config_{run_id}_{embedding_slug}.json"),
        "test_questions": os.path.join(RUNS_DIR, f"test_questions_{run_id}_{embedding_slug}.csv"),
    }

    shutil.copyfile(SETTINGS_PATH, snapshot_paths["settings"])
    with open(snapshot_paths["source_config"], "w", encoding="utf-8") as source_snapshot:
        json.dump(export_active_source_snapshot(), source_snapshot, ensure_ascii=False, indent=2)
    shutil.copyfile(TEST_FILE, snapshot_paths["test_questions"])

    metadata = {
        "run_id": run_id,
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "llm_model": SETTINGS["llm"]["model"],
        "embedding_model": SETTINGS["embedding"]["model"],
        "settings_path": SETTINGS_PATH,
        "settings_sha256": sha256_file(SETTINGS_PATH),
        "source_config_path": SOURCE_CONFIG_PATH,
        "source_config_sha256": sha256_file(SOURCE_CONFIG_PATH),
        "test_questions_path": TEST_FILE,
        "test_questions_sha256": sha256_file(TEST_FILE),
        "archived_files": snapshot_paths,
    }

    metadata_path = os.path.join(RUNS_DIR, f"run_metadata_{run_id}_{embedding_slug}.json")
    with open(metadata_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, ensure_ascii=False, indent=2)

    snapshot_paths["metadata"] = metadata_path
    return {
        "metadata": metadata,
        "paths": snapshot_paths,
    }


def run_single_question(question: str) -> dict:
    """Прогоняет один вопрос через RAG pipeline."""
    from src.copilot import answer
    return answer(question)


def normalize_match_text(text: str) -> str:
    text = text.lower().replace("ё", "е")
    text = re.sub(r"[^\w\s-]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def stem_token(token: str) -> str:
    if len(token) <= 3:
        return token

    russian_suffixes = (
        "иями", "ями", "ами", "иями", "ости", "ость", "ением", "ений", "ение",
        "ения", "овать", "ировать", "ского", "скому", "скими", "ского", "овых",
        "овой", "ового", "ыми", "ими", "ого", "его", "ому", "ему", "иях", "ах",
        "ях", "ия", "ий", "иям", "ию", "ия", "ые", "ие", "ый", "ий", "ой", "ая",
        "яя", "ое", "ее", "ам", "ям", "ов", "ев", "ом", "ем", "ах", "ях", "ы",
        "и", "а", "я", "е", "у", "ю", "о",
    )
    english_suffixes = ("ingly", "edly", "ing", "edly", "ed", "es", "s")
    suffixes = english_suffixes if re.fullmatch(r"[a-z-]+", token) else russian_suffixes

    for suffix in suffixes:
        if token.endswith(suffix) and len(token) - len(suffix) >= 3:
            return token[:-len(suffix)]

    return token


def stem_phrase(text: str) -> str:
    tokens = re.findall(r"[\w-]+", normalize_match_text(text))
    return " ".join(stem_token(token) for token in tokens)


def keyword_matches(answer_text: str, keyword: str) -> bool:
    normalized_answer = normalize_match_text(answer_text)
    normalized_keyword = normalize_match_text(keyword)
    if normalized_keyword and normalized_keyword in normalized_answer:
        return True

    stemmed_answer = stem_phrase(answer_text)
    stemmed_keyword = stem_phrase(keyword)
    if stemmed_keyword and stemmed_keyword in stemmed_answer:
        return True

    answer_tokens = set(stemmed_answer.split())
    keyword_tokens = [token for token in stemmed_keyword.split() if len(token) >= 3]
    if not keyword_tokens:
        return False

    return all(
        any(
            answer_token.startswith(keyword_token[:4]) or keyword_token.startswith(answer_token[:4])
            for answer_token in answer_tokens
        )
        for keyword_token in keyword_tokens
    )


def check_answer_contains(answer_text: str, expected_keywords: str) -> dict:
    """Проверяет, содержит ли ответ ожидаемые ключевые слова."""
    if not expected_keywords:
        return {"matched": [], "missed": [], "score": 1.0}

    keywords = [kw.strip() for kw in expected_keywords.split(",") if kw.strip()]
    matched = [kw for kw in keywords if keyword_matches(answer_text, kw)]
    missed = [kw for kw in keywords if kw not in matched]

    score = len(matched) / len(keywords) if keywords else 1.0
    return {"matched": matched, "missed": missed, "score": score}


def check_doc_coverage(items: list[dict], expected_source: str) -> dict:
    """Проверяет покрытие ожидаемых документов в переданном списке элементов."""
    if not expected_source:
        return {"matched": [], "missed": [], "score": 1.0}

    expected_docs = [s.strip() for s in expected_source.split(",")]
    matched = []

    for item in items:
        title = item.get("title", "")
        for expected in expected_docs:
            if expected.lower() in title.lower() and expected not in matched:
                matched.append(expected)

    missed = [expected for expected in expected_docs if expected not in matched]
    score = len(matched) / len(expected_docs) if expected_docs else 1.0
    return {"matched": matched, "missed": missed, "score": score}


def content_passes(category: str, keyword_score: float, retrieval_match: bool, source_match: bool) -> bool:
    if keyword_score >= 0.5:
        return True

    if category.startswith("wiki_") and retrieval_match and source_match and keyword_score >= (1 / 3):
        return True

    return False


def classify_failure(result: dict) -> str:
    if result["strict_pass"]:
        return ""

    if not result["expected_escalation"]:
        if not result["retrieval_match"]:
            return "retrieval_miss"
        if not result["source_match"]:
            return "citation_drift"
        if not result["content_pass"]:
            return "answer_semantic_gap" if result["keyword_score"] > 0 else "strict_keyword_miss"

    return "strict_keyword_miss"


def evaluate_question(index: int, total: int, q: dict) -> tuple[int, dict, str]:
    """Выполняет оценку одного вопроса и возвращает результат + строку статуса."""
    start = time.time()

    try:
        response = run_single_question(q["question"])
        elapsed = time.time() - start

        keyword_check = check_answer_contains(
            response.get("answer", ""),
            q["expected_answer_contains"],
        )
        response_sources = response.get("sources", [])
        cited_sources = response.get("cited_sources", response_sources)
        retrieval_results = response.get("retrieval_results", [])
        retrieval_sources = response.get("retrieval_sources", retrieval_results)
        citation_check = check_doc_coverage(
            response_sources,
            q["expected_source_doc"],
        )
        retrieval_check = check_doc_coverage(
            retrieval_sources,
            q["expected_source_doc"],
        )
        escalation_correct = (
            response.get("needs_escalation", False) == q["expected_escalation"]
        )
        source_match = citation_check["score"] >= 0.5
        retrieval_match = retrieval_check["score"] >= 0.5
        content_pass = content_passes(
            q["category"],
            keyword_check["score"],
            retrieval_match,
            source_match,
        )
        strict_pass = escalation_correct and (
            q["expected_escalation"] or
            (
                content_pass and
                retrieval_match and
                source_match
            )
        )

        result = {
            "question": q["question"],
            "category": q["category"],
            "expected_escalation": q["expected_escalation"],
            "actual_escalation": response.get("needs_escalation", False),
            "escalation_correct": escalation_correct,
            "strict_pass": strict_pass,
            "content_pass": content_pass,
            "confidence": response.get("confidence", ""),
            "keyword_score": keyword_check["score"],
            "keywords_matched": "; ".join(keyword_check["matched"]),
            "keywords_missed": "; ".join(keyword_check["missed"]),
            "citation_score": citation_check["score"],
            "citation_docs_matched": "; ".join(citation_check["matched"]),
            "citation_docs_missed": "; ".join(citation_check["missed"]),
            "source_match": source_match,
            "retrieval_score": retrieval_check["score"],
            "retrieval_docs_matched": "; ".join(retrieval_check["matched"]),
            "retrieval_docs_missed": "; ".join(retrieval_check["missed"]),
            "retrieval_match": retrieval_match,
            "source_titles": "; ".join(source.get("title", "") for source in response_sources),
            "cited_source_titles": "; ".join(source.get("title", "") for source in cited_sources),
            "retrieval_titles": "; ".join(result.get("title", "") for result in retrieval_results),
            "retrieval_source_titles": "; ".join(source.get("title", "") for source in retrieval_sources),
            "answer_preview": response.get("answer", "")[:200],
            "processing_time_ms": response.get("processing_time_ms", int(elapsed * 1000)),
        }
        result["failure_type"] = classify_failure(result)

        status = "OK" if strict_pass else "FAIL"
        status_line = (
            f"[{index}/{total}] {q['question'][:60]}... "
            f"{status} ({result['processing_time_ms']}ms, {response.get('confidence', '?')})"
        )
        return index, result, status_line

    except Exception as e:
        result = {
            "question": q["question"],
            "category": q["category"],
            "expected_escalation": q["expected_escalation"],
            "actual_escalation": None,
            "escalation_correct": False,
            "strict_pass": False,
            "content_pass": False,
            "confidence": "error",
            "keyword_score": 0,
            "keywords_matched": "",
            "keywords_missed": q["expected_answer_contains"],
            "citation_score": 0,
            "citation_docs_matched": "",
            "citation_docs_missed": q["expected_source_doc"],
            "source_match": False,
            "retrieval_score": 0,
            "retrieval_docs_matched": "",
            "retrieval_docs_missed": q["expected_source_doc"],
            "retrieval_match": False,
            "source_titles": "",
            "cited_source_titles": "",
            "retrieval_titles": "",
            "retrieval_source_titles": "",
            "answer_preview": f"ERROR: {e}",
            "processing_time_ms": 0,
            "failure_type": "retrieval_miss" if not q["expected_escalation"] else "strict_keyword_miss",
        }
        status_line = f"[{index}/{total}] {q['question'][:60]}... ERROR: {e}"
        return index, result, status_line


def run_evaluation():
    """Прогоняет весь eval set и считает метрики."""
    questions = load_test_questions()
    total = len(questions)
    run_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    workers = max(1, min(DEFAULT_EVAL_WORKERS, 8))
    indexed_questions = list(enumerate(questions, 1))
    indexed_results = {}

    print(f"=== Evaluation Run: {total} вопросов | workers={workers} ===\n")

    with ThreadPoolExecutor(max_workers=workers) as executor:
        future_to_index = {
            executor.submit(evaluate_question, index, total, q): index
            for index, q in indexed_questions
        }
        for future in as_completed(future_to_index):
            index, result, status_line = future.result()
            indexed_results[index] = result
            print(status_line)

    results = [indexed_results[index] for index, _ in indexed_questions]

    # Сохраняем результаты
    results_paths = save_results(results, run_id)
    metrics = compute_metrics(results)
    metadata_bundle = save_run_metadata(run_id)
    report_paths = generate_report(results, metrics, run_id, metadata_bundle)

    print(f"\n=== Результаты сохранены ===")
    print(f"  eval_results.csv: {results_paths['latest']}")
    print(f"  archive results: {results_paths['archive']}")
    print(f"  eval_report.md: {report_paths['latest']}")
    print(f"  archive report: {report_paths['archive']}")
    print(f"  run metadata: {metadata_bundle['paths']['metadata']}")
    print_metrics_summary(metrics)


def save_results(results: list[dict], run_id: str) -> dict:
    """Сохраняет результаты в CSV."""
    os.makedirs(RUNS_DIR, exist_ok=True)
    embedding_slug = slugify(SETTINGS["embedding"]["model"])
    archive_file = os.path.join(
        RUNS_DIR,
        f"eval_results_{run_id}_{embedding_slug}.csv",
    )

    fieldnames = [
        "question", "category", "expected_escalation", "actual_escalation",
        "escalation_correct", "strict_pass", "content_pass", "failure_type",
        "confidence", "keyword_score",
        "keywords_matched", "keywords_missed", "citation_score",
        "citation_docs_matched", "citation_docs_missed", "source_match",
        "retrieval_score", "retrieval_docs_matched", "retrieval_docs_missed",
        "retrieval_match", "source_titles", "cited_source_titles",
        "retrieval_titles", "retrieval_source_titles",
        "answer_preview", "processing_time_ms",
    ]
    for path in [RESULTS_FILE, archive_file]:
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for r in results:
                writer.writerow(r)

    return {"latest": RESULTS_FILE, "archive": archive_file}


def compute_metrics(results: list[dict]) -> dict:
    """Считает агрегированные метрики."""
    total = len(results)
    if total == 0:
        return {}

    # По категориям
    categories = {}
    for r in results:
        cat = r["category"]
        if cat not in categories:
            categories[cat] = []
        categories[cat].append(r)

    # Общие метрики
    escalation_correct = sum(1 for r in results if r["escalation_correct"])
    keyword_scores = [r["keyword_score"] for r in results if r["keyword_score"] is not None]
    citation_scores = [r["citation_score"] for r in results if r["citation_score"] is not None]
    retrieval_scores = [r["retrieval_score"] for r in results if r["retrieval_score"] is not None]
    processing_times = [r["processing_time_ms"] for r in results if r["processing_time_ms"] > 0]

    # Escalation precision/recall
    true_escalation = [r for r in results if r["expected_escalation"]]
    predicted_escalation = [r for r in results if r["actual_escalation"]]
    true_positive_esc = [r for r in results if r["expected_escalation"] and r["actual_escalation"]]

    escalation_precision = (
        len(true_positive_esc) / len(predicted_escalation)
        if predicted_escalation else 0
    )
    escalation_recall = (
        len(true_positive_esc) / len(true_escalation)
        if true_escalation else 0
    )

    # Non-escalation (должны ответить)
    should_answer = [r for r in results if not r["expected_escalation"]]
    answered_well = [r for r in should_answer if r["content_pass"]]
    citation_matches = [r for r in should_answer if r["source_match"]]
    retrieval_matches = [r for r in should_answer if r["retrieval_match"]]
    strict_passes = [r for r in should_answer if r["strict_pass"]]
    failure_types = {}
    for result in results:
        failure_type = result.get("failure_type", "")
        if not failure_type:
            continue
        failure_types[failure_type] = failure_types.get(failure_type, 0) + 1

    metrics = {
        "total_questions": total,
        "escalation_accuracy": escalation_correct / total,
        "escalation_precision": escalation_precision,
        "escalation_recall": escalation_recall,
        "avg_keyword_score": sum(keyword_scores) / len(keyword_scores) if keyword_scores else 0,
        "avg_citation_score": sum(citation_scores) / len(citation_scores) if citation_scores else 0,
        "avg_retrieval_score": sum(retrieval_scores) / len(retrieval_scores) if retrieval_scores else 0,
        "answer_quality_rate": len(answered_well) / len(should_answer) if should_answer else 0,
        "citation_match_rate": len(citation_matches) / len(should_answer) if should_answer else 0,
        "retrieval_match_rate": len(retrieval_matches) / len(should_answer) if should_answer else 0,
        "strict_pass_rate": len(strict_passes) / len(should_answer) if should_answer else 0,
        "avg_processing_time_ms": sum(processing_times) / len(processing_times) if processing_times else 0,
        "failure_types": failure_types,
        "categories": {},
    }

    for cat, cat_results in categories.items():
        cat_esc_correct = sum(1 for r in cat_results if r["escalation_correct"])
        cat_kw_scores = [r["keyword_score"] for r in cat_results]
        cat_citation_scores = [r["citation_score"] for r in cat_results]
        cat_retrieval_scores = [r["retrieval_score"] for r in cat_results]
        cat_should_answer = [r for r in cat_results if not r["expected_escalation"]]
        cat_strict_passes = [r for r in cat_should_answer if r["strict_pass"]]
        cat_content_passes = [r for r in cat_should_answer if r["content_pass"]]
        metrics["categories"][cat] = {
            "count": len(cat_results),
            "escalation_accuracy": cat_esc_correct / len(cat_results),
            "avg_keyword_score": sum(cat_kw_scores) / len(cat_kw_scores) if cat_kw_scores else 0,
            "avg_citation_score": sum(cat_citation_scores) / len(cat_citation_scores) if cat_citation_scores else 0,
            "avg_retrieval_score": sum(cat_retrieval_scores) / len(cat_retrieval_scores) if cat_retrieval_scores else 0,
            "answer_quality_rate": len(cat_content_passes) / len(cat_should_answer) if cat_should_answer else 0,
            "strict_pass_rate": len(cat_strict_passes) / len(cat_should_answer) if cat_should_answer else 0,
        }

    return metrics


def print_metrics_summary(metrics: dict):
    """Выводит метрики в консоль."""
    print(f"\n{'='*50}")
    print(f"МЕТРИКИ EVALUATION")
    print(f"{'='*50}")
    print(f"Всего вопросов:           {metrics['total_questions']}")
    print(f"Escalation accuracy:      {metrics['escalation_accuracy']:.1%}")
    print(f"Escalation precision:     {metrics['escalation_precision']:.1%}")
    print(f"Escalation recall:        {metrics['escalation_recall']:.1%}")
    print(f"Avg keyword score:        {metrics['avg_keyword_score']:.1%}")
    print(f"Avg retrieval score:      {metrics['avg_retrieval_score']:.1%}")
    print(f"Avg citation score:       {metrics['avg_citation_score']:.1%}")
    print(f"Answer quality rate:      {metrics['answer_quality_rate']:.1%}")
    print(f"Retrieval match rate:     {metrics['retrieval_match_rate']:.1%}")
    print(f"Citation match rate:      {metrics['citation_match_rate']:.1%}")
    print(f"Strict pass rate:         {metrics['strict_pass_rate']:.1%}")
    print(f"Avg processing time:      {metrics['avg_processing_time_ms']:.0f} ms")
    if metrics.get("failure_types"):
        print(f"\nТипы провалов:")
        for failure_type, count in sorted(metrics["failure_types"].items()):
            print(f"  {failure_type}: {count}")
    print(f"\nПо категориям:")
    for cat, cat_m in metrics["categories"].items():
        print(
            f"  {cat} ({cat_m['count']}): "
            f"esc_acc={cat_m['escalation_accuracy']:.0%}, "
            f"kw={cat_m['avg_keyword_score']:.0%}, "
            f"retr={cat_m['avg_retrieval_score']:.0%}, "
            f"cit={cat_m['avg_citation_score']:.0%}, "
            f"strict={cat_m['strict_pass_rate']:.0%}"
        )


def generate_report(results: list[dict], metrics: dict, run_id: str, metadata_bundle: dict) -> dict:
    """Генерирует markdown eval report."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    os.makedirs(RUNS_DIR, exist_ok=True)
    embedding_model = SETTINGS["embedding"]["model"]
    llm_model = SETTINGS["llm"]["model"]
    metadata = metadata_bundle["metadata"]
    snapshot_paths = metadata_bundle["paths"]
    archive_file = os.path.join(
        RUNS_DIR,
        f"eval_report_{run_id}_{slugify(embedding_model)}.md",
    )

    report = f"""# Evaluation Report: AI Onboarding Copilot

**Дата:** {timestamp}
**Тестовых вопросов:** {metrics['total_questions']}
**Test file:** {os.path.relpath(TEST_FILE, PROJECT_ROOT)}
**Модель:** {llm_model}
**Embedding:** {embedding_model}
**Vector Store:** ChromaDB (cosine similarity)
**Settings SHA-256:** `{metadata['settings_sha256'][:12]}...`
**Source config SHA-256:** `{metadata['source_config_sha256'][:12]}...`
**Test set SHA-256:** `{metadata['test_questions_sha256'][:12]}...`

---

## Snapshot Files

- [run_metadata_{run_id}_{slugify(embedding_model)}.json]({snapshot_paths['metadata']})
- [settings_{run_id}_{slugify(embedding_model)}.json]({snapshot_paths['settings']})
- [source_config_{run_id}_{slugify(embedding_model)}.json]({snapshot_paths['source_config']})
- [test_questions_{run_id}_{slugify(embedding_model)}.csv]({snapshot_paths['test_questions']})

---

## Сводка метрик

| Метрика | Результат | Цель (PRD) |
|---------|-----------|------------|
| Escalation accuracy | **{metrics['escalation_accuracy']:.1%}** | ≥90% |
| Escalation precision | **{metrics['escalation_precision']:.1%}** | ≥90% |
| Escalation recall | **{metrics['escalation_recall']:.1%}** | 100% |
| Avg keyword match | **{metrics['avg_keyword_score']:.1%}** | ≥80% |
| Avg retrieval score | **{metrics['avg_retrieval_score']:.1%}** | ≥80% |
| Avg citation score | **{metrics['avg_citation_score']:.1%}** | ≥80% |
| Answer quality rate | **{metrics['answer_quality_rate']:.1%}** | ≥80% |
| Retrieval match rate | **{metrics['retrieval_match_rate']:.1%}** | ≥80% |
| Citation match rate | **{metrics['citation_match_rate']:.1%}** | ≥80% |
| Strict pass rate | **{metrics['strict_pass_rate']:.1%}** | ≥75% |
| Avg processing time | **{metrics['avg_processing_time_ms']:.0f} ms** | <10,000 ms |

---

## Результаты по категориям

| Категория | Кол-во | Escalation acc. | Avg keyword score | Avg retrieval score | Avg citation score | Strict pass |
|-----------|--------|----------------|-------------------|---------------------|--------------------|-------------|
"""
    for cat, cat_m in sorted(metrics["categories"].items()):
        report += (
            f"| {cat} | {cat_m['count']} | {cat_m['escalation_accuracy']:.0%} | "
            f"{cat_m['avg_keyword_score']:.0%} | {cat_m['avg_retrieval_score']:.0%} | "
            f"{cat_m['avg_citation_score']:.0%} | {cat_m['strict_pass_rate']:.0%} |\n"
        )

    if metrics.get("failure_types"):
        report += """

## Классификация провалов

| Тип | Кол-во |
|-----|--------|
"""
        for failure_type, count in sorted(metrics["failure_types"].items()):
            report += f"| {failure_type} | {count} |\n"

    # Ошибки
    failures = [r for r in results if not r["strict_pass"]]

    if failures:
        report += f"""
---

## Ошибки и проблемы ({len(failures)})

| Вопрос | Категория | Тип | Chosen citation | Retrieval docs | Проблема |
|--------|-----------|-----|-----------------|----------------|----------|
"""
        for f in failures:
            problems = []
            if not f["escalation_correct"]:
                problems.append(f"esc: ожидалось {f['expected_escalation']}, получено {f['actual_escalation']}")
            if not f["content_pass"] and not f["expected_escalation"]:
                problems.append(f"keywords missed: {f['keywords_missed']}")
            if not f["retrieval_match"] and not f["expected_escalation"]:
                problems.append(f"retrieval missed: {f['retrieval_docs_missed']}")
            if not f["source_match"] and not f["expected_escalation"]:
                problems.append(f"citation missed: {f['citation_docs_missed']}")
            report += (
                f"| {f['question'][:50]}... | {f['category']} | {f['failure_type'] or 'n/a'} | "
                f"{f['source_titles'] or '—'} | {f['retrieval_source_titles'] or '—'} | "
                f"{'; '.join(problems)} |\n"
            )

    category_names = ", ".join(sorted(metrics["categories"].keys()))
    report += f"""
---

## Методология

- **Тестовый набор:** {metrics['total_questions']} вопросов, категории: {category_names}
- **Keyword matching:** прямое и fuzzy-сопоставление ожидаемых ключевых слов/фраз
- **Escalation check:** бинарное сравнение expected vs actual needs_escalation
- **Retrieval coverage:** проверка, нашёлся ли ожидаемый документ в retrieval sources
- **Citation coverage:** проверка, сослался ли финальный ответ на ожидаемый документ
- **Strict pass:** для answerable-вопросов требует content pass + retrieval match + citation match + корректную escalation
- **Failure types:** `retrieval_miss`, `citation_drift`, `answer_semantic_gap`, `strict_keyword_miss`

## Ограничения

- Синтетический тестовый набор (не реальные вопросы пользователей)
- Даже fuzzy keyword matching остаётся прокси-метрикой и не заменяет ручной review
- Нет ручной проверки hallucination (требует human review)
- Для специальных regression-сценариев можно использовать `EVAL_TEST_FILE=eval/regression_questions.csv`
"""

    for path in [REPORT_FILE, archive_file]:
        with open(path, "w", encoding="utf-8") as f:
            f.write(report)

    return {"latest": REPORT_FILE, "archive": archive_file}


if __name__ == "__main__":
    run_evaluation()
