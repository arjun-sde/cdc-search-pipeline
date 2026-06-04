import json
import os
import tempfile
import unittest

from app.search_queries.impl.mock_product_search_query_service import MockProductSearchQueryService


class MockProductSearchQueryServiceTestCase(unittest.TestCase):
    def test_search_products_applies_text_and_filter_queries(self) -> None:
        documents = {
            "1": {
                "id": 1,
                "sku": "SKU-1001",
                "name": "Mechanical Keyboard",
                "description": "Hot-swappable keyboard",
                "price": "129.99",
                "inventory_count": 15,
                "is_active": True,
            },
            "2": {
                "id": 2,
                "sku": "SKU-1002",
                "name": "Gaming Mouse",
                "description": "Wireless mouse",
                "price": "79.99",
                "inventory_count": 0,
                "is_active": True,
            },
        }

        with tempfile.TemporaryDirectory() as temp_dir:
            index_path = os.path.join(temp_dir, "products.json")
            with open(index_path, "w", encoding="utf-8") as handle:
                json.dump(documents, handle)

            service = MockProductSearchQueryService(index_path)
            result = service.search_products(
                q="keyboard",
                min_price=100,
                max_price=150,
                is_active=True,
                in_stock=True,
                limit=10,
                offset=0,
            )

            self.assertEqual(result["total"], 1)
            self.assertEqual(result["items"][0]["id"], 1)


if __name__ == "__main__":
    unittest.main()
