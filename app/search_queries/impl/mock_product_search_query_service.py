import json
import os
from typing import Any, Dict, Optional

from app.search_queries.interface.product_search_query_service_interface import (
    ProductSearchQueryServiceInterface,
)


class MockProductSearchQueryService(ProductSearchQueryServiceInterface):
    def __init__(self, index_file_path: str):
        self.index_file_path = index_file_path

    def search_products(
        self,
        q: Optional[str],
        min_price: Optional[float],
        max_price: Optional[float],
        is_active: Optional[bool],
        in_stock: Optional[bool],
        limit: int,
        offset: int,
    ) -> Dict[str, Any]:
        documents = list(self._read_documents().values())
        items = [self._normalize(document) for document in documents]
        filtered = [
            item
            for item in items
            if self._matches(item, q, min_price, max_price, is_active, in_stock)
        ]

        return {
            "total": len(filtered),
            "items": filtered[offset : offset + limit],
        }

    def _read_documents(self) -> Dict[str, Any]:
        if not os.path.exists(self.index_file_path):
            return {}

        with open(self.index_file_path, "r", encoding="utf-8") as handle:
            payload = handle.read().strip()
            return json.loads(payload) if payload else {}

    def _normalize(self, document: Dict[str, Any]) -> Dict[str, Any]:
        normalized = dict(document)
        normalized["id"] = int(normalized["id"])
        normalized["price"] = float(normalized["price"])
        normalized["inventory_count"] = int(normalized["inventory_count"])
        normalized["is_active"] = bool(normalized["is_active"])
        return normalized

    def _matches(
        self,
        item: Dict[str, Any],
        q: Optional[str],
        min_price: Optional[float],
        max_price: Optional[float],
        is_active: Optional[bool],
        in_stock: Optional[bool],
    ) -> bool:
        if q:
            query = q.strip().lower()
            haystack = " ".join(
                str(item.get(field, "")).lower() for field in ("sku", "name", "description")
            )
            if query not in haystack:
                return False

        if min_price is not None and item["price"] < min_price:
            return False

        if max_price is not None and item["price"] > max_price:
            return False

        if is_active is not None and item["is_active"] != is_active:
            return False

        if in_stock is True and item["inventory_count"] <= 0:
            return False

        if in_stock is False and item["inventory_count"] > 0:
            return False

        return True
