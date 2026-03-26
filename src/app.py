"""
Streamlit chat UI for AI Onboarding Copilot.
Запуск: streamlit run src/app.py
"""

from __future__ import annotations

import os
import sys

import streamlit as st


PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from src.copilot import answer
from src.logger import get_escalated_questions
from src.refresh_service import ensure_scheduler_started, load_refresh_state
from src.source_registry import summarize_source_config, load_registry
from src.ui_theme import apply_editorial_theme


@st.cache_resource(show_spinner=False)
def _start_refresh_scheduler() -> bool:
    ensure_scheduler_started()
    return True


_start_refresh_scheduler()

st.set_page_config(
    page_title="AI Onboarding Copilot",
    page_icon="🎓",
    layout="wide",
)

apply_editorial_theme("chat")

refresh_state = load_refresh_state()
registry = load_registry(persist_if_migrated=False)
is_maintenance = refresh_state.get("status") == "running"
has_queued_refresh = bool(refresh_state.get("queued_action"))
escalated = get_escalated_questions(limit=5)

with st.sidebar:
    st.title("AI Onboarding Copilot")
    st.markdown(
        "Ассистент для онбординга новых сотрудников. "
        "Отвечает на вопросы по активной версии базы знаний."
    )

    st.divider()
    st.subheader("Статус KB")
    if is_maintenance:
        st.warning(refresh_state.get("message") or "База знаний обновляется.")
        st.progress(
            int(refresh_state.get("progress_percent", 0)),
            text=refresh_state.get("progress_phase") or "Обновление KB",
        )
        if refresh_state.get("progress_details"):
            st.caption(refresh_state["progress_details"])
    elif has_queued_refresh:
        st.info(refresh_state.get("message") or "Следующее обновление KB уже поставлено в очередь.")
        if refresh_state.get("progress_phase"):
            st.caption(refresh_state["progress_phase"])
    else:
        status_label = refresh_state.get("status", "idle")
        if status_label == "success":
            st.success(refresh_state.get("message") or "Последнее обновление прошло успешно.")
        elif status_label == "error":
            st.error(refresh_state.get("last_error") or "Последнее обновление завершилось с ошибкой.")
        else:
            st.caption("Обновление не выполняется.")
    st.caption(f"Активные источники: {summarize_source_config(registry)}")
    if refresh_state.get("last_success_at"):
        st.caption(f"Последний успешный refresh: {refresh_state['last_success_at']}")

    st.divider()
    st.subheader("Пробелы в KB")
    if escalated:
        for item in escalated:
            st.markdown(f"- _{item['question']}_")
    else:
        st.markdown("_Пока нет вопросов без ответа._")

    st.divider()
    st.caption("v2.0 chat app | DeepSeek V3 + ChromaDB + Streamlit")

st.title("Задайте вопрос")
st.caption("Чат отвечает по active базе знаний и показывает источники, на которых основан ответ.")

if is_maintenance:
    st.warning("Сейчас идёт обновление базы знаний. Новые вопросы временно недоступны.")
    st.progress(
        int(refresh_state.get("progress_percent", 0)),
        text=refresh_state.get("progress_phase") or "Обновление KB",
    )
    if refresh_state.get("progress_details"):
        st.caption(refresh_state["progress_details"])
elif has_queued_refresh:
    st.info("Следующее обновление KB уже поставлено в очередь. Пока можно продолжать задавать вопросы по текущей active версии.")

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg["role"] == "assistant" and "metadata" in msg:
            meta = msg["metadata"]
            confidence = meta.get("confidence", "")
            if confidence == "high":
                st.success(f"Уверенность: высокая | {meta.get('processing_time_ms', '?')} мс")
            elif confidence == "medium":
                st.warning(f"Уверенность: средняя | {meta.get('processing_time_ms', '?')} мс")
            elif confidence == "low":
                st.error(f"Уверенность: низкая — эскалация | {meta.get('processing_time_ms', '?')} мс")

            sources = meta.get("sources", [])
            if sources:
                with st.expander("Источники"):
                    for source in sources:
                        platform = source.get("platform", source.get("source_platform", ""))
                        title = source.get("title", "")
                        url = source.get("url", source.get("source_url", ""))
                        if url:
                            st.markdown(f"- **{platform}**: [{title}]({url})")
                        else:
                            st.markdown(f"- **{platform}**: {title}")

prompt = st.chat_input("Ваш вопрос...")
if prompt:
    refresh_state = load_refresh_state()
    if refresh_state.get("status") == "running":
        st.warning("База знаний всё ещё обновляется. Попробуйте снова через минуту.")
        st.stop()

    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Ищу ответ в активной базе знаний..."):
            result = answer(prompt)

        st.markdown(result["answer"])

        confidence = result.get("confidence", "")
        processing_time = result.get("processing_time_ms", "?")
        if confidence == "high":
            st.success(f"Уверенность: высокая | {processing_time} мс")
        elif confidence == "medium":
            st.warning(f"Уверенность: средняя | {processing_time} мс")
        elif confidence == "low":
            st.error(f"Уверенность: низкая — эскалация | {processing_time} мс")

        sources = result.get("sources", [])
        if sources:
            with st.expander("Источники"):
                for source in sources:
                    platform = source.get("platform", source.get("source_platform", ""))
                    title = source.get("title", "")
                    url = source.get("url", source.get("source_url", ""))
                    if url:
                        st.markdown(f"- **{platform}**: [{title}]({url})")
                    else:
                        st.markdown(f"- **{platform}**: {title}")

    st.session_state.messages.append({
        "role": "assistant",
        "content": result["answer"],
        "metadata": {
            "confidence": result.get("confidence"),
            "sources": result.get("sources", []),
            "needs_escalation": result.get("needs_escalation"),
            "processing_time_ms": result.get("processing_time_ms"),
        },
    })
