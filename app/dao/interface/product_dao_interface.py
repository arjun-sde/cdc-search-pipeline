from typing import Any, Dict, Optional


class ProductDAOInterface:
    def create(self, product: Dict[str, Any]) -> Dict[str, Any]:
        raise NotImplementedError

    def get_by_id(self, product_id: int) -> Optional[Dict[str, Any]]:
        raise NotImplementedError

    def update(self, product_id: int, updates: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        raise NotImplementedError

    def delete(self, product_id: int) -> bool:
        raise NotImplementedError
