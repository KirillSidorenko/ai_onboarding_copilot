from __future__ import annotations

import unittest
from unittest.mock import patch

from chromadb.errors import NotFoundError

from src import retrieval


class RetrievalResilienceTestCase(unittest.TestCase):
    def test_with_collection_retry_refreshes_stale_handle(self) -> None:
        class StaleCollection:
            def count(self):
                raise NotFoundError("stale collection")

        class FreshCollection:
            def count(self):
                return 42

        collections = [StaleCollection(), FreshCollection()]

        def fake_get_collection(*, force_refresh: bool = False):
            if force_refresh:
                return collections[1]
            return collections[0]

        with patch.object(retrieval, "get_collection", side_effect=fake_get_collection):
            result = retrieval._with_collection_retry(lambda collection: collection.count())

        self.assertEqual(result, 42)


if __name__ == "__main__":
    unittest.main()
