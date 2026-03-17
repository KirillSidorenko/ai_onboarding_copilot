"""
Логирование запросов и ответов в CSV.
"""

import csv
import os
import threading
from datetime import datetime

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG_DIR = os.path.join(PROJECT_ROOT, "logs")
LOG_FILE = os.path.join(LOG_DIR, "query_log.csv")
LOG_WRITE_LOCK = threading.Lock()

FIELDNAMES = [
    "timestamp",
    "question",
    "answer",
    "confidence",
    "sources",
    "needs_escalation",
    "retrieval_scores",
    "processing_time_ms",
]


def ensure_log_file():
    """Создаёт директорию и файл лога с заголовками, если не существуют."""
    os.makedirs(LOG_DIR, exist_ok=True)
    if not os.path.exists(LOG_FILE):
        with open(LOG_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
            writer.writeheader()


def log_query(
    question: str,
    answer: str,
    confidence: str,
    sources: list[dict],
    needs_escalation: bool,
    retrieval_scores: list[float],
    processing_time_ms: int,
):
    """Записывает запрос и ответ в CSV лог."""
    sources_str = "; ".join(
        f"{s.get('platform', s.get('source_platform', ''))}: {s.get('title', '')}"
        for s in sources
    )
    scores_str = ", ".join(f"{s:.3f}" for s in retrieval_scores)

    row = {
        "timestamp": datetime.now().isoformat(),
        "question": question,
        "answer": answer[:500],  # Обрезаем длинные ответы
        "confidence": confidence,
        "sources": sources_str,
        "needs_escalation": str(needs_escalation),
        "retrieval_scores": scores_str,
        "processing_time_ms": str(processing_time_ms),
    }

    with LOG_WRITE_LOCK:
        ensure_log_file()
        with open(LOG_FILE, "a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
            writer.writerow(row)


def get_escalated_questions(limit: int = 10) -> list[dict]:
    """Возвращает последние эскалированные вопросы для gap-анализа."""
    ensure_log_file()

    escalated = []
    try:
        with open(LOG_FILE, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row.get("needs_escalation") == "True":
                    escalated.append({
                        "timestamp": row["timestamp"],
                        "question": row["question"],
                    })
    except FileNotFoundError:
        return []

    return escalated[-limit:]
