"""
Streamlit admin app for knowledge source management.
Запуск: streamlit run src/admin_app.py
"""

from __future__ import annotations

import copy
import os
import sys

import pandas as pd
import streamlit as st


PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from src.refresh_service import ensure_scheduler_started, load_refresh_state, queue_refresh_job, update_schedule_settings
from src.source_discovery import discover_source
from src.source_registry import (
    load_registry,
    reset_draft_from_active,
    set_draft_entry_enabled,
    summarize_source_config,
    update_draft_platform_settings,
    upsert_draft_entry,
    delete_draft_entry,
    validate_source_tree,
)
from src.ui_theme import apply_editorial_theme


@st.cache_resource(show_spinner=False)
def _start_refresh_scheduler() -> bool:
    ensure_scheduler_started()
    return True


def _persistent_segmented_control(*, key: str, options: list[str], default: str) -> str:
    current_value = st.session_state.get(key)
    if current_value not in options:
        st.session_state[key] = default

    selection = st.segmented_control(
        key,
        options,
        key=key,
        selection_mode="single",
        label_visibility="collapsed",
        width="stretch",
    )
    return selection or default


def _draft_rows(registry: dict) -> list[dict]:
    rows = []
    draft = registry["draft"]
    for entry in draft["google_drive"]["entries"]:
        rows.append({
            "platform": "Google Drive",
            "title": entry["title"],
            "kind": entry["kind"],
            "scope": "with subfolders" if entry.get("include_subfolders") else "direct only",
            "enabled": entry.get("enabled", True),
            "entry_id": entry["entry_id"],
            "url": entry.get("url", ""),
        })
    for entry in draft["kaiten"]["entries"]:
        scope = "whole board" if not entry.get("column_ids") else f"{len(entry['column_ids'])} columns"
        rows.append({
            "platform": "Kaiten",
            "title": entry["title"],
            "kind": entry["kind"],
            "scope": scope,
            "enabled": entry.get("enabled", True),
            "entry_id": entry["entry_id"],
            "url": entry.get("url", ""),
        })
    for entry in draft["yandex_wiki"]["entries"]:
        scope = "section" if entry.get("kind") == "section" or entry.get("include_descendants") else "article"
        rows.append({
            "platform": "Yandex Wiki",
            "title": entry["title"],
            "kind": entry["kind"],
            "scope": scope,
            "enabled": entry.get("enabled", True),
            "entry_id": entry["entry_id"],
            "url": entry.get("url", ""),
        })
    return rows


def _render_entry_controls(platform_key: str, entry: dict, *, disabled: bool = False) -> None:
    with st.container(border=True):
        left, middle, right = st.columns([6, 2, 2])
        left.markdown(f"**{entry['title']}**")
        left.caption(f"{entry['kind']} | {entry.get('url', '')}")
        middle.caption("Статус")
        middle.write("Активен" if entry.get("enabled", True) else "Выключен")

        toggle_label = "Выключить" if entry.get("enabled", True) else "Включить"
        if right.button(toggle_label, key=f"toggle:{platform_key}:{entry['entry_id']}", disabled=disabled):
            set_draft_entry_enabled(platform_key, entry["entry_id"], not entry.get("enabled", True))
            st.rerun()

        delete_col, info_col = st.columns([2, 8])
        if delete_col.button("Удалить", key=f"delete:{platform_key}:{entry['entry_id']}", disabled=disabled):
            delete_draft_entry(platform_key, entry["entry_id"])
            st.rerun()

        if platform_key == "google_drive" and entry.get("kind") == "folder":
            info_col.caption(
                "Подпапки: включены" if entry.get("include_subfolders") else "Подпапки: выключены"
            )
        elif platform_key == "kaiten":
            columns = entry.get("column_ids", [])
            info_col.caption("Вся доска" if not columns else f"Колонки: {', '.join(columns)}")
        elif platform_key == "yandex_wiki":
            info_col.caption(
                "Раздел с потомками" if entry.get("include_descendants") else "Одна статья"
            )


def _render_pending_source(discovery: dict, registry: dict, *, disabled: bool = False) -> None:
    platform = discovery["platform"]
    entry = copy.deepcopy(discovery["entry"])
    preview = discovery.get("preview", {})

    st.success(f"Источник распознан: {entry['title']}")

    with st.form("add_source_form"):
        if platform == "google_drive" and discovery["kind"] == "folder":
            include_subfolders = st.checkbox("Включать подпапки", value=entry.get("include_subfolders", False))
            preview_count = preview.get("document_count", 0)
            st.caption(f"Найдено Google Docs в папке: {preview_count}")
            if preview.get("documents"):
                st.caption("Первые найденные документы:")
                for item in preview["documents"]:
                    st.markdown(f"- [{item['title']}]({item['url']})")
            entry["include_subfolders"] = include_subfolders

        if platform == "kaiten":
            current_space_id = registry["draft"]["kaiten"].get("space_id", "")
            discovered_space_id = preview.get("space_id", "")
            if discovered_space_id and current_space_id and current_space_id != discovered_space_id:
                st.error(
                    f"Доска относится к space_id={discovered_space_id}, а в draft уже настроен space_id={current_space_id}."
                )
            elif discovered_space_id and not current_space_id:
                st.info(f"space_id будет автоматически сохранён как {discovered_space_id}")

            whole_board = st.checkbox("Индексировать всю доску", value=True)
            selected_columns = []
            columns = preview.get("columns", [])
            if not whole_board and columns:
                column_options = {item["title"]: item["id"] for item in columns}
                selected_labels = st.multiselect("Колонки", list(column_options.keys()))
                selected_columns = [column_options[label] for label in selected_labels]
            elif columns:
                st.caption(f"Доступно колонок: {len(columns)}")
            entry["column_ids"] = selected_columns if not whole_board else []

        if platform == "yandex_wiki":
            mode = st.radio(
                "Как добавить wiki-источник",
                options=["Только статья", "Весь раздел"],
                horizontal=True,
            )
            if mode == "Весь раздел":
                entry["kind"] = "section"
                entry["include_descendants"] = True
                st.caption(f"Найдено дочерних страниц: {preview.get('descendant_count', 0)}")
            else:
                entry["kind"] = "article"
                entry["include_descendants"] = False

        submitted = st.form_submit_button("Добавить в черновик", disabled=disabled)
        if submitted:
            if platform == "kaiten":
                discovered_space_id = preview.get("space_id", "")
                if discovered_space_id:
                    update_draft_platform_settings("kaiten", space_id=discovered_space_id)
            upsert_draft_entry(platform, entry)
            st.session_state.pop("pending_source", None)
            st.rerun()


def _render_refresh_progress(refresh_state: dict) -> None:
    queued_action = refresh_state.get("queued_action")
    is_running = refresh_state.get("status") == "running"
    if not is_running and not queued_action:
        return

    if is_running:
        title = "Идёт обновление KB"
        tone = st.warning
    else:
        title = "Задача поставлена в очередь"
        tone = st.info

    action_label = {
        "refresh_active": "Переиндексация текущей active KB",
        "publish_draft": "Публикация draft и переиндексация KB",
    }.get(queued_action, "Фоновое обновление базы знаний")

    with st.container(border=True):
        tone(title)
        st.progress(
            int(refresh_state.get("progress_percent", 0)),
            text=refresh_state.get("progress_phase") or action_label,
        )
        if refresh_state.get("progress_details"):
            st.write(refresh_state["progress_details"])
        if queued_action and not is_running:
            st.caption(action_label)
        if refresh_state.get("last_started_at"):
            st.caption(f"Старт: {refresh_state['last_started_at']}")


@st.fragment(run_every=3)
def _render_sources_publish_panel() -> None:
    registry = load_registry(persist_if_migrated=False)
    refresh_state = load_refresh_state()
    draft_errors = validate_source_tree(registry["draft"])
    refresh_is_busy = refresh_state.get("status") == "running" or bool(refresh_state.get("queued_action"))
    metadata = registry.get("metadata", {})

    with st.container(border=True):
        button_col, status_col = st.columns([2, 5])
        if button_col.button(
            "Обновить базу знаний",
            key="sources-publish-refresh",
            type="primary",
            use_container_width=True,
            disabled=refresh_is_busy or bool(draft_errors),
        ):
            queue_refresh_job(
                "publish_draft",
                message="Запрошена публикация черновика и обновление KB.",
            )
            st.rerun(scope="fragment")

        if refresh_state.get("status") == "running":
            status_col.warning("База знаний сейчас обновляется.")
        elif refresh_state.get("queued_action") == "publish_draft":
            status_col.info("Обновление KB уже поставлено в очередь.")
        elif draft_errors:
            status_col.error("Черновик нельзя опубликовать, пока не исправлены ошибки конфигурации.")
        else:
            status_col.success("Изменения источников уже сохранены в черновике. Можно обновлять KB.")

        changed_at = metadata.get("draft_changed_at") or "ещё не менялся"
        status_col.caption(f"Последнее изменение draft: {changed_at}")
        status_col.caption(
            "Все изменения на этой вкладке сохраняются в черновик автоматически. "
            "Эта кнопка публикует текущий черновик в active KB и запускает переиндексацию."
        )

        if refresh_state.get("status") == "running" or refresh_state.get("queued_action") == "publish_draft":
            _render_refresh_progress(refresh_state)


@st.fragment(run_every=3)
def _render_refresh_controls() -> None:
    registry = load_registry(persist_if_migrated=False)
    refresh_state = load_refresh_state()
    draft_errors = validate_source_tree(registry["draft"])
    refresh_is_busy = refresh_state.get("status") == "running" or bool(refresh_state.get("queued_action"))

    _render_refresh_progress(refresh_state)

    action_col_1, action_col_2 = st.columns(2)
    with action_col_1:
        if st.button("Обновить active KB сейчас", key="refresh-active-now", disabled=refresh_is_busy):
            queue_refresh_job(
                "refresh_active",
                message="Запрошено ручное обновление active базы знаний.",
            )
            st.rerun(scope="fragment")

    with action_col_2:
        if st.button(
            "Опубликовать draft и обновить KB",
            key="publish-draft-refresh",
            disabled=refresh_is_busy or bool(draft_errors),
        ):
            queue_refresh_job(
                "publish_draft",
                message="Запрошена публикация черновика и обновление KB.",
            )
            st.rerun(scope="fragment")


_start_refresh_scheduler()

st.set_page_config(
    page_title="KB Admin",
    page_icon="🛠️",
    layout="wide",
)

apply_editorial_theme("admin")

registry = load_registry()
refresh_state = load_refresh_state()
draft_errors = validate_source_tree(registry["draft"])
active_summary = summarize_source_config({"active": registry["active"]})
draft_summary = summarize_source_config({"active": registry["draft"]})

st.title("Управление базой знаний")
st.caption(
    "Черновик источников редактируется отдельно от active KB. "
    "Изменения попадают в чат только после публикации и переиндексации."
)

with st.sidebar:
    st.subheader("Active vs Draft")
    st.caption(f"Active: {active_summary}")
    st.caption(f"Draft: {draft_summary}")
    if refresh_state.get("status") == "running":
        st.warning(refresh_state.get("message") or "Сейчас идёт обновление KB.")
        if refresh_state.get("progress_phase"):
            st.caption(f"Этап: {refresh_state['progress_phase']}")
        if refresh_state.get("progress_details"):
            st.caption(refresh_state["progress_details"])
    elif refresh_state.get("queued_action"):
        st.info(refresh_state.get("message") or "Задача на обновление KB поставлена в очередь.")
    elif refresh_state.get("status") == "error":
        st.error(refresh_state.get("last_error") or "Последнее обновление завершилось с ошибкой.")
    elif refresh_state.get("status") == "success":
        st.success(refresh_state.get("message") or "Последнее обновление прошло успешно.")

if draft_errors:
    st.error("В черновике есть проблемы:\n" + "\n".join(f"- {error}" for error in draft_errors))

active_section = _persistent_segmented_control(
    key="admin_section",
    options=["Обзор", "Источники", "Обновление знаний"],
    default="Обзор",
)

if active_section == "Обзор":
    draft_rows = _draft_rows(registry)

    metric_a, metric_b, metric_c = st.columns(3)
    metric_a.metric("Active KB", active_summary)
    metric_b.metric("Draft KB", draft_summary)
    metric_c.metric("Refresh status", refresh_state.get("status", "idle"))

    if draft_rows:
        st.dataframe(pd.DataFrame(draft_rows), use_container_width=True, hide_index=True)
    else:
        st.info("В черновике пока нет источников.")

    reset_col, info_col = st.columns([2, 8])
    if reset_col.button("Сбросить draft к active", disabled=refresh_state.get("status") == "running"):
        reset_draft_from_active()
        st.rerun()
    info_col.caption("Используйте это, если хотите отменить все неподтверждённые изменения источников.")

elif active_section == "Источники":
    st.subheader("Черновик источников")
    _render_sources_publish_panel()

    st.divider()
    st.subheader("Добавить источник по ссылке")
    with st.form("discover_source_form"):
        source_url = st.text_input(
            "Ссылка на Google Doc/Drive folder, Kaiten board или Yandex Wiki article",
            placeholder="Вставьте URL источника",
        )
        analyze_clicked = st.form_submit_button("Распознать источник")
        if analyze_clicked and source_url.strip():
            try:
                st.session_state["pending_source"] = discover_source(source_url)
                st.session_state.pop("pending_source_error", None)
            except Exception as exc:
                st.session_state["pending_source_error"] = str(exc)
                st.session_state.pop("pending_source", None)

    if st.session_state.get("pending_source_error"):
        st.error(st.session_state["pending_source_error"])
    if st.session_state.get("pending_source"):
        _render_pending_source(st.session_state["pending_source"], registry)

    st.divider()
    st.subheader("Kaiten workspace")
    kaiten_col_1, kaiten_col_2 = st.columns([3, 2])
    with kaiten_col_1:
        space_id_value = st.text_input("Kaiten space_id", value=registry["draft"]["kaiten"].get("space_id", ""))
    with kaiten_col_2:
        if st.button("Сохранить space_id"):
            update_draft_platform_settings("kaiten", space_id=space_id_value.strip())
            st.rerun()

    st.divider()
    platform_label = _persistent_segmented_control(
        key="sources_platform_section",
        options=["Google Drive", "Kaiten", "Yandex Wiki"],
        default="Google Drive",
    )
    platform_key = {
        "Google Drive": "google_drive",
        "Kaiten": "kaiten",
        "Yandex Wiki": "yandex_wiki",
    }[platform_label]
    enabled_now = registry["draft"][platform_key].get("enabled", True)
    toggle_label = "Отключить платформу" if enabled_now else "Включить платформу"
    if st.button(toggle_label, key=f"platform-toggle:{platform_key}"):
        update_draft_platform_settings(platform_key, enabled=not enabled_now)
        st.rerun()
    st.caption("Платформа включена" if enabled_now else "Платформа выключена")
    entries = registry["draft"][platform_key]["entries"]
    if not entries:
        st.caption("Пока пусто.")
    for entry in entries:
        _render_entry_controls(platform_key, entry)

else:
    st.subheader("Расписание")
    with st.form("refresh_schedule_form"):
        enabled = st.checkbox("Автообновление включено", value=refresh_state.get("enabled", False))
        interval_hours = st.number_input(
            "Интервал, часы",
            min_value=1,
            max_value=168,
            value=int(refresh_state.get("interval_hours", 24)),
            step=1,
        )
        schedule_saved = st.form_submit_button("Сохранить расписание")
        if schedule_saved:
            update_schedule_settings(enabled=enabled, interval_hours=int(interval_hours))
            st.rerun()

    st.caption(f"Следующий запуск: {refresh_state.get('next_run_at') or 'не запланирован'}")
    if refresh_state.get("last_started_at"):
        st.caption(f"Последний старт: {refresh_state['last_started_at']}")
    if refresh_state.get("last_finished_at"):
        st.caption(f"Последнее завершение: {refresh_state['last_finished_at']}")

    st.divider()
    _render_refresh_controls()
