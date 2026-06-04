import json
import ssl
import urllib.request
from base64 import b64encode
from typing import Any, Dict, Optional

from app.search_queries.interface.product_search_query_service_interface import (
    ProductSearchQueryServiceInterface,
)


class HttpProductSearchQueryServiceBase(ProductSearchQueryServiceInterface):
    def __init__(
        self,
        index_name: str,
        base_url: str,
        username: str = "",
        password: str = "",
        verify_tls: bool = False,
    ):
        self.index_name = index_name
        self.base_url = base_url.rstrip("/")
        self.username = username
        self.password = password
        self.verify_tls = verify_tls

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
        body = self._build_query(
            q=q,
            min_price=min_price,
            max_price=max_price,
            is_active=is_active,
            in_stock=in_stock,
            limit=limit,
            offset=offset,
        )
        response = self._request("POST", f"/{self.index_name}/_search", body)
        hits = response.get("hits", {})
        total = hits.get("total", {})

        if isinstance(total, dict):
            total_value = total.get("value", 0)
        else:
            total_value = int(total)

        return {
            "total": total_value,
            "items": [self._normalize_hit(hit.get("_source", {})) for hit in hits.get("hits", [])],
        }

    def _build_query(
        self,
        q: Optional[str],
        min_price: Optional[float],
        max_price: Optional[float],
        is_active: Optional[bool],
        in_stock: Optional[bool],
        limit: int,
        offset: int,
    ) -> Dict[str, Any]:
        must = []
        filter_clauses = []

        if q:
            must.append(
                {
                    "multi_match": {
                        "query": q,
                        "fields": ["name^3", "description", "sku^2"],
                    }
                }
            )

        if min_price is not None or max_price is not None:
            range_query: Dict[str, Any] = {}
            if min_price is not None:
                range_query["gte"] = min_price
            if max_price is not None:
                range_query["lte"] = max_price
            filter_clauses.append({"range": {"price": range_query}})

        if is_active is not None:
            filter_clauses.append({"term": {"is_active": is_active}})

        if in_stock is True:
            filter_clauses.append({"range": {"inventory_count": {"gt": 0}}})
        elif in_stock is False:
            filter_clauses.append({"term": {"inventory_count": 0}})

        bool_query: Dict[str, Any] = {"filter": filter_clauses}
        if must:
            bool_query["must"] = must
        else:
            bool_query["must"] = [{"match_all": {}}]

        return {
            "from": offset,
            "size": limit,
            "query": {"bool": bool_query},
            "sort": [{"_score": "desc"}, {"updated_at": "desc"}],
        }

    def _normalize_hit(self, source: Dict[str, Any]) -> Dict[str, Any]:
        document = dict(source)
        if "price" in document:
            document["price"] = float(document["price"])
        if "id" in document:
            document["id"] = int(document["id"])
        return document

    def _request(self, method: str, path: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        url = f"{self.base_url}{path}"
        request = urllib.request.Request(
            url=url,
            data=json.dumps(payload).encode("utf-8"),
            method=method,
        )
        request.add_header("Content-Type", "application/json")

        if self.username:
            auth_bytes = f"{self.username}:{self.password}".encode("utf-8")
            request.add_header("Authorization", f"Basic {b64encode(auth_bytes).decode('ascii')}")

        context = None
        if not self.verify_tls and url.startswith("https://"):
            context = ssl._create_unverified_context()

        with urllib.request.urlopen(request, context=context) as response:
            return json.loads(response.read().decode("utf-8"))
