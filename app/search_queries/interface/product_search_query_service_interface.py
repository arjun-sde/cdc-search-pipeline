from typing import Any, Dict, Optional


class ProductSearchQueryServiceInterface:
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
        raise NotImplementedError
