from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status

from app.api.dependencies import get_product_search_service, get_product_service
from app.schemas.product_schemas import (
    ProductCreateRequest,
    ProductResponse,
    ProductSearchResponse,
    ProductUpdateRequest,
)
from app.services.impl.product_search_service_impl import ProductSearchServiceImpl
from app.services.impl.product_service_impl import ProductServiceImpl

router = APIRouter(prefix="/products", tags=["products"])


@router.post("", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
def create_product(
    request: ProductCreateRequest,
    product_service: ProductServiceImpl = Depends(get_product_service),
) -> ProductResponse:
    return ProductResponse(**product_service.create_product(request))


@router.get("/search", response_model=ProductSearchResponse)
def search_products(
    q: Optional[str] = Query(default=None),
    min_price: Optional[float] = Query(default=None, ge=0),
    max_price: Optional[float] = Query(default=None, ge=0),
    is_active: Optional[bool] = Query(default=None),
    in_stock: Optional[bool] = Query(default=None),
    limit: int = Query(default=10, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    search_service: ProductSearchServiceImpl = Depends(get_product_search_service),
) -> ProductSearchResponse:
    result = search_service.search_products(
        q=q,
        min_price=min_price,
        max_price=max_price,
        is_active=is_active,
        in_stock=in_stock,
        limit=limit,
        offset=offset,
    )
    return ProductSearchResponse(**result)


@router.get("/{product_id}", response_model=ProductResponse)
def get_product(
    product_id: int,
    product_service: ProductServiceImpl = Depends(get_product_service),
) -> ProductResponse:
    product = product_service.get_product(product_id)
    if product is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="product not found")
    return ProductResponse(**product)


@router.put("/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: int,
    request: ProductUpdateRequest,
    product_service: ProductServiceImpl = Depends(get_product_service),
) -> ProductResponse:
    try:
        product = product_service.update_product(product_id, request)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    if product is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="product not found")

    return ProductResponse(**product)


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(
    product_id: int,
    product_service: ProductServiceImpl = Depends(get_product_service),
) -> Response:
    deleted = product_service.delete_product(product_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="product not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
