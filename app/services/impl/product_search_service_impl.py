from typing import Any, Dict, Optional

from app.search_queries.interface.product_search_query_service_interface import (
    ProductSearchQueryServiceInterface,
)
from app.services.interface.product_search_service_interface import ProductSearchServiceInterface


class ProductSearchServiceImpl(ProductSearchServiceInterface):
    def __init__(self, query_service: ProductSearchQueryServiceInterface):
        self.query_service = query_service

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
        return self.query_service.search_products(
            q=q,
            min_price=min_price,
            max_price=max_price,
            is_active=is_active,
            in_stock=in_stock,
            limit=limit,
            offset=offset,
        )
