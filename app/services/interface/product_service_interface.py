from typing import Any, Dict, Optional

from app.schemas.product_schemas import ProductCreateRequest, ProductUpdateRequest


class ProductServiceInterface:
    def create_product(self, request: ProductCreateRequest) -> Dict[str, Any]:
        raise NotImplementedError

    def get_product(self, product_id: int) -> Optional[Dict[str, Any]]:
        raise NotImplementedError

    def update_product(self, product_id: int, request: ProductUpdateRequest) -> Optional[Dict[str, Any]]:
        raise NotImplementedError

    def delete_product(self, product_id: int) -> bool:
        raise NotImplementedError
