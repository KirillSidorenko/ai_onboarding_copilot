from __future__ import annotations

import unittest
from unittest.mock import patch

from sources.kaiten_loader import load_kaiten
from sources.yandex_wiki_loader import load_yandex_wiki


class KaitenLoaderTestCase(unittest.TestCase):
    @patch("sources.kaiten_loader.fetch_card_details")
    @patch("sources.kaiten_loader.fetch_board_cards")
    @patch("sources.kaiten_loader.fetch_board_columns")
    @patch("sources.kaiten_loader.fetch_board_title")
    @patch("sources.kaiten_loader.load_source_tree")
    def test_column_filtering_limits_cards(
        self,
        mock_load_source_tree,
        mock_fetch_board_title,
        mock_fetch_board_columns,
        mock_fetch_board_cards,
        mock_fetch_card_details,
    ) -> None:
        mock_load_source_tree.return_value = {
            "google_drive": {"enabled": False, "entries": []},
            "kaiten": {
                "enabled": True,
                "space_id": "space-1",
                "entries": [
                    {
                        "board_id": "board-1",
                        "title": "Board 1",
                        "enabled": True,
                        "column_ids": ["100"],
                    }
                ],
            },
            "yandex_wiki": {"enabled": False, "entries": []},
        }
        mock_fetch_board_title.return_value = "Board 1"
        mock_fetch_board_columns.return_value = {100: "Todo", 200: "Done"}
        mock_fetch_board_cards.return_value = [
            {"id": 1, "title": "Keep me", "column_id": 100, "archived": False, "description": "One"},
            {"id": 2, "title": "Skip me", "column_id": 200, "archived": False, "description": "Two"},
        ]
        mock_fetch_card_details.side_effect = lambda card_id: {
            1: {"id": 1, "title": "Keep me", "column_id": 100, "description": "One"},
            2: {"id": 2, "title": "Skip me", "column_id": 200, "description": "Two"},
        }[card_id]

        chunks = load_kaiten()

        self.assertEqual(len(chunks), 1)
        self.assertEqual(chunks[0]["title"], "Keep me")


class YandexWikiLoaderTestCase(unittest.TestCase):
    @patch("sources.yandex_wiki_loader.fetch_wiki_page")
    @patch("sources.yandex_wiki_loader.list_pages_by_prefix")
    @patch("sources.yandex_wiki_loader.is_yandex_wiki_configured")
    @patch("sources.yandex_wiki_loader.load_source_tree")
    def test_section_entry_expands_descendants(
        self,
        mock_load_source_tree,
        mock_is_configured,
        mock_list_pages_by_prefix,
        mock_fetch_wiki_page,
    ) -> None:
        mock_load_source_tree.return_value = {
            "google_drive": {"enabled": False, "entries": []},
            "kaiten": {"enabled": False, "space_id": "", "entries": []},
            "yandex_wiki": {
                "enabled": True,
                "entries": [
                    {
                        "kind": "section",
                        "slug": "onboarding",
                        "enabled": True,
                        "include_descendants": True,
                    }
                ],
            },
        }
        mock_is_configured.return_value = True
        mock_list_pages_by_prefix.return_value = [
            {"slug": "onboarding/policies", "title": "Policies"},
            {"slug": "onboarding/sla", "title": "SLA"},
        ]
        mock_fetch_wiki_page.side_effect = lambda slug: {
            "title": slug.split("/")[-1].title(),
            "content": "## Section\nBody text",
        }

        chunks = load_yandex_wiki()

        self.assertEqual(len(chunks), 2)
        self.assertEqual({chunk["title"] for chunk in chunks}, {"Policies", "Sla"})


if __name__ == "__main__":
    unittest.main()
