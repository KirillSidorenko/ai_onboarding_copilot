"""
Логика эскалации: определяет, нужно ли передавать вопрос человеку.
"""

import json
import os

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SETTINGS_PATH = os.path.join(PROJECT_ROOT, "config", "settings.json")

with open(SETTINGS_PATH) as f:
    SETTINGS = json.load(f)

CONFIDENCE_THRESHOLD = SETTINGS["escalation"]["confidence_threshold"]


def should_escalate(confidence: str, retrieval_results: list[dict]) -> bool:
    """
    Определяет, нужна ли эскалация.

    Эскалация нужна если:
    1. Confidence == "low"
    2. Нет релевантных результатов retrieval
    """
    if confidence == "low":
        return True

    if not retrieval_results:
        return True

    return False


def format_escalation_message(question: str, partial_context: list[dict] = None) -> str:
    """
    Формирует сообщение для эскалации.
    """
    message = (
        "🔍 **Не нашёл ответа в базе знаний.**\n\n"
        "Этот вопрос выходит за рамки текущей базы знаний или требует уточнения. "
        "Рекомендую обратиться к тимлиду или наставнику.\n"
    )

    if partial_context:
        message += "\n**Возможно релевантные источники:**\n"
        for ctx in partial_context[:2]:
            message += f"- {ctx.get('title', '')} → {ctx.get('section', '')}\n"

    return message
