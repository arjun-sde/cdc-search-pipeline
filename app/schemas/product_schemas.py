from typing import List, Optional

from pydantic import BaseModel, Field


class ProductCreateRequest(BaseModel):
    sku: str = Field(min_length=1, max_length=100)
    name: str = Field(min_length=1, max_length=255)
    description: Optional[str] = None
    price: float = Field(gt=0)
    inventory_count: int = Field(ge=0)
    is_active: bool = True


class ProductUpdateRequest(BaseModel):
    sku: Optional[str] = Field(default=None, min_length=1, max_length=100)
    name: Optional[str] = Field(default=None, min_length=1, max_length=255)
    description: Optional[str] = None
    price: Optional[float] = Field(default=None, gt=0)
    inventory_count: Optional[int] = Field(default=None, ge=0)
    is_active: Optional[bool] = None


class ProductResponse(BaseModel):
    id: int
    sku: str
    name: str
    description: Optional[str] = None
    price: float
    inventory_count: int
    is_active: bool
    updated_at: str


class ProductSearchHit(BaseModel):
    id: int
    sku: str
    name: str
    description: Optional[str] = None
    price: float
    inventory_count: int
    is_active: bool


class ProductSearchResponse(BaseModel):
    total: int
    items: List[ProductSearchHit]
