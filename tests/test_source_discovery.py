from __future__ import annotations

import unittest

from src.source_discovery import parse_source_url


class SourceDiscoveryParsingTestCase(unittest.TestCase):
    def test_parse_google_doc_url(self) -> None:
        parsed = parse_source_url("https://docs.google.com/document/d/abc123/edit")
        self.assertEqual(parsed["platform"], "google_drive")
        self.assertEqual(parsed["kind"], "document")
        self.assertEqual(parsed["id"], "abc123")

    def test_parse_google_drive_folder_url(self) -> None:
        parsed = parse_source_url("https://drive.google.com/drive/folders/folder456")
        self.assertEqual(parsed["platform"], "google_drive")
        self.assertEqual(parsed["kind"], "folder")
        self.assertEqual(parsed["id"], "folder456")

    def test_parse_kaiten_board_url(self) -> None:
        parsed = parse_source_url("https://workspace.kaiten.ru/space/123/board/456")
        self.assertEqual(parsed["platform"], "kaiten")
        self.assertEqual(parsed["kind"], "board")
        self.assertEqual(parsed["id"], "456")

    def test_parse_yandex_wiki_url(self) -> None:
        parsed = parse_source_url("https://wiki.yandex.ru/onboarding/policies/")
        self.assertEqual(parsed["platform"], "yandex_wiki")
        self.assertEqual(parsed["kind"], "article")
        self.assertEqual(parsed["id"], "onboarding/policies")


if __name__ == "__main__":
    unittest.main()
