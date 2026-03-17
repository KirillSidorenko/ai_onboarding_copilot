from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src import refresh_service
from src import source_registry


class RefreshServiceStateTestCase(unittest.TestCase):
    def test_update_schedule_persists_next_run(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            state_path = Path(temp_dir) / "kb_refresh.json"
            lock_path = Path(temp_dir) / "kb_refresh.lock"

            with patch.object(refresh_service, "REFRESH_STATE_PATH", str(state_path)), patch.object(
                refresh_service, "REFRESH_LOCK_PATH", str(lock_path)
            ):
                state = refresh_service.update_schedule_settings(enabled=True, interval_hours=12)
                self.assertTrue(state["enabled"])
                self.assertEqual(state["interval_hours"], 12)
                self.assertIsNotNone(state["next_run_at"])

                stored = json.loads(state_path.read_text(encoding="utf-8"))
                self.assertEqual(stored["interval_hours"], 12)

    def test_manual_request_makes_refresh_due(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            state_path = Path(temp_dir) / "kb_refresh.json"
            lock_path = Path(temp_dir) / "kb_refresh.lock"

            with patch.object(refresh_service, "REFRESH_STATE_PATH", str(state_path)), patch.object(
                refresh_service, "REFRESH_LOCK_PATH", str(lock_path)
            ):
                refresh_service.load_refresh_state()
                state = refresh_service.request_manual_refresh()
                self.assertTrue(refresh_service.refresh_is_due(state))

    def test_queue_refresh_job_persists_pending_state(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            state_path = Path(temp_dir) / "kb_refresh.json"
            lock_path = Path(temp_dir) / "kb_refresh.lock"

            with patch.object(refresh_service, "REFRESH_STATE_PATH", str(state_path)), patch.object(
                refresh_service, "REFRESH_LOCK_PATH", str(lock_path)
            ):
                state = refresh_service.queue_refresh_job(
                    "refresh_active",
                    message="Запрошено ручное обновление active базы знаний.",
                )
                self.assertEqual(state["queued_action"], "refresh_active")
                self.assertEqual(state["progress_phase"], "В очереди")
                self.assertEqual(state["status"], "idle")

    def test_publish_validation_error_clears_queue_and_marks_error(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            state_path = Path(temp_dir) / "kb_refresh.json"
            lock_path = Path(temp_dir) / "kb_refresh.lock"
            source_path = Path(temp_dir) / "source_config.json"

            with patch.object(refresh_service, "REFRESH_STATE_PATH", str(state_path)), patch.object(
                refresh_service, "REFRESH_LOCK_PATH", str(lock_path)
            ), patch.object(source_registry, "SOURCE_CONFIG_PATH", str(source_path)):
                source_registry.load_registry()
                source_registry.upsert_draft_entry(
                    "kaiten",
                    {
                        "board_id": "board-1",
                        "title": "Board 1",
                        "url": "/board/board-1",
                        "enabled": True,
                        "column_ids": [],
                    },
                )
                refresh_service.queue_refresh_job("publish_draft", message="Публикуем draft.")

                with self.assertRaises(ValueError):
                    refresh_service.publish_draft_and_refresh()

                state = refresh_service.load_refresh_state()
                self.assertEqual(state["status"], "error")
                self.assertIsNone(state["queued_action"])
                self.assertIn("Kaiten space_id is required", state["last_error"])


if __name__ == "__main__":
    unittest.main()
