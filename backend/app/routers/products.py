from fastapi import Depends, Request
from app.routers.auth import require_admin
from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query
from app.models import ProductOut, ProductUpdate
from app.services import product_service

router = APIRouter(prefix="/api/products", tags=["products"])


@router.get("", response_model=List[ProductOut])
def get_products(
    request: Request,
    active_only: bool = Query(default=True),
    category: Optional[str] = Query(default=None),
    keyword: Optional[str] = Query(default=None),
):
    return product_service.list_products(
        active_only=active_only or (request.session.get("user") or {}).get("role") != "admin",
        category=category,
        keyword=keyword,
    )


@router.patch("/{product_id}", dependencies=[Depends(require_admin)], response_model=ProductOut)
def patch_product(product_id: str, payload: ProductUpdate):
    if payload.is_active and payload.price is None:
        from app.repositories.product_repo import fetch_product_by_id
        product = fetch_product_by_id(product_id)
        if product and product["price"] is None:
            raise HTTPException(400, "請先設定定價")
    updated = product_service.edit_product(
        product_id=product_id,
        price=payload.price,
        is_active=payload.is_active,
    )
    if not updated:
        raise HTTPException(status_code=404, detail="找不到該產品")
    return updated
