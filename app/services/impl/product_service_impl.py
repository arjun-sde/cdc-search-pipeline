from typing import Any, Dict, Optional

from app.dao.interface.product_dao_interface import ProductDAOInterface
from app.schemas.product_schemas import ProductCreateRequest, ProductUpdateRequest
from app.services.interface.product_service_interface import ProductServiceInterface


class ProductServiceImpl(ProductServiceInterface):
    def __init__(self, dao: ProductDAOInterface):
        self.dao = dao

    def create_product(self, request: ProductCreateRequest) -> Dict[str, Any]:
        return self.dao.create(request.model_dump())

    def get_product(self, product_id: int) -> Optional[Dict[str, Any]]:
        return self.dao.get_by_id(product_id)

    def update_product(self, product_id: int, request: ProductUpdateRequest) -> Optional[Dict[str, Any]]:
        updates = request.model_dump(exclude_none=True)
        return self.dao.update(product_id, updates)

    def delete_product(self, product_id: int) -> bool:
        return self.dao.delete(product_id)
