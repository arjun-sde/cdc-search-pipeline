from decimal import Decimal
from typing import Any, Dict, Optional

from app.core.db import get_connection
from app.dao.interface.product_dao_interface import ProductDAOInterface


class ProductDAOImpl(ProductDAOInterface):
    def __init__(self, database_url: str):
        self.database_url = database_url

    def create(self, product: Dict[str, Any]) -> Dict[str, Any]:
        query = """
            INSERT INTO public.products (
                sku,
                name,
                description,
                price,
                inventory_count,
                is_active
            )
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING id, sku, name, description, price, inventory_count, is_active, updated_at
        """

        with get_connection(self.database_url) as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    query,
                    (
                        product["sku"],
                        product["name"],
                        product.get("description"),
                        product["price"],
                        product["inventory_count"],
                        product["is_active"],
                    ),
                )
                row = cursor.fetchone()
                connection.commit()
                return self._serialize(row)

    def get_by_id(self, product_id: int) -> Optional[Dict[str, Any]]:
        query = """
            SELECT id, sku, name, description, price, inventory_count, is_active, updated_at
            FROM public.products
            WHERE id = %s
        """

        with get_connection(self.database_url) as connection:
            with connection.cursor() as cursor:
                cursor.execute(query, (product_id,))
                row = cursor.fetchone()
                return self._serialize(row) if row else None

    def update(self, product_id: int, updates: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        if not updates:
            raise ValueError("at least one field is required for update")

        set_clauses = []
        values = []

        for field_name, field_value in updates.items():
            set_clauses.append(f"{field_name} = %s")
            values.append(field_value)

        set_clauses.append("updated_at = NOW()")
        values.append(product_id)

        query = f"""
            UPDATE public.products
            SET {", ".join(set_clauses)}
            WHERE id = %s
            RETURNING id, sku, name, description, price, inventory_count, is_active, updated_at
        """

        with get_connection(self.database_url) as connection:
            with connection.cursor() as cursor:
                cursor.execute(query, values)
                row = cursor.fetchone()
                connection.commit()
                return self._serialize(row) if row else None

    def delete(self, product_id: int) -> bool:
        query = "DELETE FROM public.products WHERE id = %s"

        with get_connection(self.database_url) as connection:
            with connection.cursor() as cursor:
                cursor.execute(query, (product_id,))
                deleted = cursor.rowcount > 0
                connection.commit()
                return deleted

    def _serialize(self, row: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        if row is None:
            return None

        product = dict(row)
        if isinstance(product.get("price"), Decimal):
            product["price"] = float(product["price"])

        if product.get("updated_at") is not None:
            product["updated_at"] = product["updated_at"].isoformat()

        return product
