from __future__ import annotations

import unittest
from unittest.mock import patch

from src import embedding_utils


class EmbeddingDownloadTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self._original_download_path = embedding_utils._download_path
        self._original_embedding_settings = dict(embedding_utils.SETTINGS["embedding"])
        embedding_utils._download_path = None

    def tearDown(self) -> None:
        embedding_utils._download_path = self._original_download_path
        embedding_utils.SETTINGS["embedding"] = self._original_embedding_settings

    def test_snapshot_download_uses_pinned_revision_from_settings(self) -> None:
        embedding_utils.SETTINGS["embedding"] = {
            **self._original_embedding_settings,
            "revision": "abc123",
        }

        with patch.object(
            embedding_utils,
            "snapshot_download",
            return_value="hf-model-cache",
        ) as snapshot_download:
            self.assertEqual(embedding_utils.ensure_embedding_model_downloaded(), "hf-model-cache")

        snapshot_download.assert_called_once_with(
            repo_id=embedding_utils.get_embedding_model_name(),
            revision="abc123",
        )


if __name__ == "__main__":
    unittest.main()
