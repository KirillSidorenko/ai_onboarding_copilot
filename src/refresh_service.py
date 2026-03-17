"""
Refresh state, scheduling, and publish helpers for the knowledge base.
"""

from __future__ import annotations

import json
import os
import threading
import time
from datetime import datetime, timedelta, timezone
from typing import Any

from src.source_registry import (
    PROJECT_ROOT,
    load_registry,
    publish_draft_to_active,
    restore_active_tree,
    validate_source_tree,
)


REFRESH_STATE_PATH = os.path.join(PROJECT_ROOT, "config", "kb_refresh.json")
REFRESH_LOCK_PATH = os.path.join(PROJECT_ROOT, "config", "kb_refresh.lock")
REFRESH_STATE_VERSION = 1
LOCK_STALE_AFTER_SECONDS = 6 * 60 * 60
SCHEDULER_POLL_SECONDS = 3

_SCHEDULER_THREAD: threading.Thread | None = None
_SCHEDULER_GUARD = threading.Lock()


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _utc_now_iso() -> str:
    return _utc_now().isoformat(timespec="seconds").replace("+00:00", "Z")


def _parse_iso(value: str | None) -> datetime | None:
    if not value:
        return None
    normalized = value.replace("Z", "+00:00")
    return datetime.fromisoformat(normalized)


def default_refresh_state() -> dict[str, Any]:
    return {
        "version": REFRESH_STATE_VERSION,
        "enabled": False,
        "interval_hours": 24,
        "status": "idle",
        "message": "",
        "last_started_at": None,
        "last_finished_at": None,
        "last_success_at": None,
        "last_error": "",
        "last_trigger": "",
        "manual_run_requested_at": None,
        "queued_action": None,
        "queued_message": "",
        "progress_phase": "",
        "progress_details": "",
        "progress_percent": 0,
        "next_run_at": None,
    }


def normalize_refresh_state(state: dict[str, Any]) -> dict[str, Any]:
    normalized = default_refresh_state()
    normalized.update(state or {})
    normalized["version"] = REFRESH_STATE_VERSION
    normalized["enabled"] = bool(normalized.get("enabled", False))
    normalized["interval_hours"] = max(1, int(normalized.get("interval_hours", 24)))
    normalized["status"] = normalized.get("status", "idle")
    normalized["message"] = normalized.get("message", "")
    normalized["last_error"] = normalized.get("last_error", "")
    normalized["last_trigger"] = normalized.get("last_trigger", "")
    normalized["queued_action"] = normalized.get("queued_action")
    normalized["queued_message"] = normalized.get("queued_message", "")
    normalized["progress_phase"] = normalized.get("progress_phase", "")
    normalized["progress_details"] = normalized.get("progress_details", "")
    normalized["progress_percent"] = max(0, min(100, int(normalized.get("progress_percent", 0))))
    if not normalized["enabled"]:
        normalized["next_run_at"] = None
    elif not normalized.get("next_run_at"):
        normalized["next_run_at"] = compute_next_run_at(normalized)
    return normalized


def load_refresh_state() -> dict[str, Any]:
    if not os.path.exists(REFRESH_STATE_PATH):
        state = default_refresh_state()
        save_refresh_state(state)
        return state

    with open(REFRESH_STATE_PATH, "r", encoding="utf-8") as state_file:
        state = json.load(state_file)
    normalized = normalize_refresh_state(state)
    if normalized != state:
        save_refresh_state(normalized)
    return normalized


def save_refresh_state(state: dict[str, Any]) -> None:
    normalized = normalize_refresh_state(state)
    with open(REFRESH_STATE_PATH, "w", encoding="utf-8") as state_file:
        json.dump(normalized, state_file, ensure_ascii=False, indent=2)


def compute_next_run_at(state: dict[str, Any]) -> str | None:
    if not state.get("enabled", False):
        return None
    last_anchor = _parse_iso(state.get("last_success_at")) or _parse_iso(state.get("last_finished_at"))
    if last_anchor is None:
        last_anchor = _utc_now()
    next_run = last_anchor + timedelta(hours=max(1, int(state.get("interval_hours", 24))))
    return next_run.isoformat(timespec="seconds").replace("+00:00", "Z")


def update_schedule_settings(*, enabled: bool, interval_hours: int) -> dict[str, Any]:
    state = load_refresh_state()
    state["enabled"] = bool(enabled)
    state["interval_hours"] = max(1, int(interval_hours))
    state["next_run_at"] = compute_next_run_at(state)
    save_refresh_state(state)
    return state


def request_manual_refresh() -> dict[str, Any]:
    state = load_refresh_state()
    state["manual_run_requested_at"] = _utc_now_iso()
    save_refresh_state(state)
    return state


def queue_refresh_job(action: str, *, message: str = "") -> dict[str, Any]:
    if action not in {"refresh_active", "publish_draft"}:
        raise ValueError(f"Unsupported refresh action: {action}")

    state = load_refresh_state()
    if state.get("status") == "running":
        return state
    state["queued_action"] = action
    state["queued_message"] = message
    state["message"] = message or state.get("message", "")
    state["progress_phase"] = "В очереди"
    state["progress_details"] = "Ожидает запуска фонового обновления."
    state["progress_percent"] = 0
    save_refresh_state(state)
    return state


def clear_manual_refresh_request() -> dict[str, Any]:
    state = load_refresh_state()
    state["manual_run_requested_at"] = None
    save_refresh_state(state)
    return state


def refresh_is_running() -> bool:
    state = load_refresh_state()
    return state.get("status") == "running"


def _lock_is_stale() -> bool:
    if not os.path.exists(REFRESH_LOCK_PATH):
        return False
    try:
        with open(REFRESH_LOCK_PATH, "r", encoding="utf-8") as lock_file:
            payload = json.load(lock_file)
        created_at = _parse_iso(payload.get("created_at"))
        if created_at is None:
            return True
        return (_utc_now() - created_at).total_seconds() > LOCK_STALE_AFTER_SECONDS
    except (OSError, json.JSONDecodeError, ValueError):
        return True


def _acquire_lock() -> bool:
    if os.path.exists(REFRESH_LOCK_PATH) and not _lock_is_stale():
        return False
    if os.path.exists(REFRESH_LOCK_PATH):
        try:
            os.remove(REFRESH_LOCK_PATH)
        except OSError:
            return False

    flags = os.O_CREAT | os.O_EXCL | os.O_WRONLY
    try:
        fd = os.open(REFRESH_LOCK_PATH, flags)
    except FileExistsError:
        return False

    payload = {
        "pid": os.getpid(),
        "created_at": _utc_now_iso(),
    }
    with os.fdopen(fd, "w", encoding="utf-8") as lock_file:
        json.dump(payload, lock_file, ensure_ascii=False, indent=2)
    return True


def _release_lock() -> None:
    if os.path.exists(REFRESH_LOCK_PATH):
        try:
            os.remove(REFRESH_LOCK_PATH)
        except OSError:
            pass


def _mark_running(trigger: str, message: str) -> dict[str, Any]:
    state = load_refresh_state()
    state["status"] = "running"
    state["message"] = message
    state["last_started_at"] = _utc_now_iso()
    state["last_trigger"] = trigger
    state["last_error"] = ""
    state["queued_action"] = None
    state["queued_message"] = ""
    state["progress_phase"] = "Подготовка"
    state["progress_details"] = "Запускаю обновление базы знаний."
    state["progress_percent"] = 2
    save_refresh_state(state)
    return state


def _mark_finished(*, success: bool, trigger: str, message: str, error: str = "") -> dict[str, Any]:
    state = load_refresh_state()
    state["status"] = "success" if success else "error"
    state["message"] = message
    state["last_finished_at"] = _utc_now_iso()
    state["last_trigger"] = trigger
    state["manual_run_requested_at"] = None
    if success:
        state["last_success_at"] = state["last_finished_at"]
        state["last_error"] = ""
        state["progress_phase"] = "Готово"
        state["progress_details"] = "Обновление успешно завершено."
        state["progress_percent"] = 100
    else:
        state["last_error"] = error
        state["progress_phase"] = "Ошибка"
        state["progress_details"] = error
    state["next_run_at"] = compute_next_run_at(state)
    save_refresh_state(state)
    return state


def _mark_terminal_error(*, trigger: str, message: str, error: str) -> dict[str, Any]:
    state = load_refresh_state()
    state["status"] = "error"
    state["message"] = message
    state["last_finished_at"] = _utc_now_iso()
    state["last_trigger"] = trigger
    state["manual_run_requested_at"] = None
    state["queued_action"] = None
    state["queued_message"] = ""
    state["last_error"] = error
    state["progress_phase"] = "Ошибка"
    state["progress_details"] = error
    state["next_run_at"] = compute_next_run_at(state)
    save_refresh_state(state)
    return state


def _update_progress(percent: int, phase: str, details: str = "") -> dict[str, Any]:
    state = load_refresh_state()
    state["progress_percent"] = max(0, min(100, int(percent)))
    state["progress_phase"] = phase
    state["progress_details"] = details
    if details:
        state["message"] = details
    save_refresh_state(state)
    return state


def run_active_refresh(*, trigger: str = "manual", message: str = "Обновление базы знаний") -> dict[str, Any]:
    if not _acquire_lock():
        return load_refresh_state()

    _mark_running(trigger, message)
    try:
        from src.ingest import run_ingest

        run_ingest(
            force_recreate=True,
            progress_callback=_update_progress,
        )
    except Exception as exc:
        error_message = str(exc)
        state = _mark_finished(
            success=False,
            trigger=trigger,
            message="Обновление базы знаний завершилось с ошибкой.",
            error=error_message,
        )
        _release_lock()
        raise
    else:
        state = _mark_finished(
            success=True,
            trigger=trigger,
            message="База знаний успешно обновлена.",
        )
        _release_lock()
        return state


def publish_draft_and_refresh() -> dict[str, Any]:
    registry = load_registry()
    draft_errors = validate_source_tree(registry["draft"])
    if draft_errors:
        error_message = "\n".join(draft_errors)
        _mark_terminal_error(
            trigger="publish",
            message="Черновик не опубликован: найдены ошибки в конфигурации источников.",
            error=error_message,
        )
        raise ValueError(error_message)

    previous_active = registry["active"]
    _update_progress(5, "Публикация черновика", "Переключаю draft в active.")
    publish_draft_to_active()

    try:
        return run_active_refresh(
            trigger="publish",
            message="Публикуем черновик и обновляем базу знаний.",
        )
    except Exception:
        restore_active_tree(previous_active)
        raise


def refresh_is_due(state: dict[str, Any] | None = None) -> bool:
    state = normalize_refresh_state(state or load_refresh_state())
    if state.get("status") == "running":
        return False
    if state.get("manual_run_requested_at"):
        return True
    if not state.get("enabled", False):
        return False
    next_run_at = _parse_iso(state.get("next_run_at"))
    if next_run_at is None:
        return False
    return _utc_now() >= next_run_at


def refresh_has_pending_job(state: dict[str, Any] | None = None) -> bool:
    state = normalize_refresh_state(state or load_refresh_state())
    return bool(state.get("queued_action"))


def _scheduler_loop() -> None:
    while True:
        try:
            state = load_refresh_state()
            if state.get("status") != "running" and state.get("queued_action") == "publish_draft":
                publish_draft_and_refresh()
            elif state.get("status") != "running" and state.get("queued_action") == "refresh_active":
                run_active_refresh(
                    trigger="queued-manual",
                    message=state.get("queued_message") or "Обновляю active базу знаний.",
                )
            elif refresh_is_due(state):
                run_active_refresh(
                    trigger="scheduled" if not state.get("manual_run_requested_at") else "manual-request",
                    message="Фоновое обновление базы знаний.",
                )
        except Exception:
            # The state file already records the latest error.
            pass
        time.sleep(SCHEDULER_POLL_SECONDS)


def ensure_scheduler_started() -> threading.Thread:
    global _SCHEDULER_THREAD
    with _SCHEDULER_GUARD:
        if _SCHEDULER_THREAD is None or not _SCHEDULER_THREAD.is_alive():
            _SCHEDULER_THREAD = threading.Thread(
                target=_scheduler_loop,
                name="kb-refresh-scheduler",
                daemon=True,
            )
            _SCHEDULER_THREAD.start()
    return _SCHEDULER_THREAD
