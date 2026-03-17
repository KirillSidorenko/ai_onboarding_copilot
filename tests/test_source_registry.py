from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src import source_registry
from src.source_registry import normalize_registry, summarize_source_config, validate_source_tree


class SourceRegistryTestCase(unittest.TestCase):
    def test_legacy_config_is_migrated_to_active_draft_structure(self) -> None:
        legacy_config = {
            "google_docs": {
                "enabled": True,
                "documents": [{"id": "doc-1", "title": "Doc 1", "url": "https://docs.google.com/document/d/doc-1"}],
            },
            "kaiten": {
                "enabled": True,
                "space_id": "space-1",
                "board_ids": ["board-1"],
            },
            "yandex_wiki": {
                "enabled": True,
                "page_slugs": ["onboarding/policies"],
            },
        }

        registry = normalize_registry(legacy_config)

        self.assertEqual(registry["version"], 2)
        self.assertIn("active", registry)
        self.assertIn("draft", registry)
        self.assertEqual(
            registry["active"]["google_drive"]["entries"][0]["entry_id"],
            "google_drive:document:doc-1",
        )
        self.assertEqual(
            registry["draft"]["kaiten"]["entries"][0]["entry_id"],
            "kaiten:board:board-1",
        )
        self.assertEqual(
            registry["active"]["yandex_wiki"]["entries"][0]["entry_id"],
            "yandex_wiki:article:onboarding/policies",
        )

    def test_validate_source_tree_detects_duplicates(self) -> None:
        tree = {
            "google_drive": {
                "enabled": True,
                "entries": [
                    {"kind": "document", "id": "doc-1", "title": "Doc 1", "url": "", "enabled": True},
                    {"kind": "document", "id": "doc-1", "title": "Doc 1 duplicate", "url": "", "enabled": True},
                ],
            },
            "kaiten": {"enabled": False, "space_id": "", "entries": []},
            "yandex_wiki": {"enabled": False, "entries": []},
        }

        errors = validate_source_tree(tree)

        self.assertEqual(len(errors), 1)
        self.assertIn("Duplicate Google Drive entry", errors[0])

    def test_summarize_source_config_supports_active_snapshot(self) -> None:
        snapshot = {
            "version": 2,
            "active": {
                "google_drive": {"enabled": True, "entries": [{"entry_id": "a"}]},
                "kaiten": {"enabled": True, "space_id": "x", "entries": [{"entry_id": "b"}, {"entry_id": "c"}]},
                "yandex_wiki": {"enabled": False, "entries": [{"entry_id": "d"}]},
            },
        }

        summary = summarize_source_config(snapshot)

        self.assertEqual(summary, "GDocs:1, Kaiten:2")

    def test_mark_draft_saved_updates_checkpoint_metadata(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            config_path = Path(temp_dir) / "source_config.json"

            timestamps = iter([
                "2026-03-17T10:00:00Z",
                "2026-03-17T10:00:00Z",
                "2026-03-17T10:00:01Z",
                "2026-03-17T10:00:02Z",
            ])

            with patch.object(source_registry, "SOURCE_CONFIG_PATH", str(config_path)), patch.object(
                source_registry,
                "_utc_now_iso",
                side_effect=lambda: next(timestamps),
            ):
                source_registry.load_registry()
                source_registry.upsert_draft_entry(
                    "google_drive",
                    {
                        "kind": "document",
                        "id": "doc-1",
                        "title": "Doc 1",
                        "url": "https://docs.google.com/document/d/doc-1",
                        "enabled": True,
                    },
                )

                changed_registry = source_registry.load_registry(persist_if_migrated=False)
                self.assertEqual(changed_registry["metadata"]["draft_changed_at"], "2026-03-17T10:00:01Z")
                self.assertEqual(changed_registry["metadata"]["draft_saved_at"], "2026-03-17T10:00:00Z")

                saved_registry = source_registry.mark_draft_saved()
                self.assertEqual(saved_registry["metadata"]["draft_saved_at"], "2026-03-17T10:00:02Z")


if __name__ == "__main__":
    unittest.main()
