from fastapi import APIRouter, HTTPException, status

from app.schemas.purchase_order import (
    PurchaseOrderCreate,
    PurchaseOrderUpdate,
)
from app.services.purchase_order_service import PurchaseOrderService

router = APIRouter(
    prefix="/purchase-orders",
    tags=["Purchase Orders"],
)

purchase_order_service = PurchaseOrderService()


@router.post(
    "/",
    status_code=status.HTTP_201_CREATED,
)
def create_purchase_order(order_data: PurchaseOrderCreate):
    try:
        return purchase_order_service.create_purchase_order(order_data)

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc


@router.get("/")
def get_all_purchase_orders():
    return purchase_order_service.get_all_purchase_orders()


@router.get("/{purchase_order_id}")
def get_purchase_order_by_id(purchase_order_id: str):
    purchase_order = purchase_order_service.get_purchase_order_by_id(purchase_order_id)

    if purchase_order is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Purchase Order '{purchase_order_id}' not found.",
        )

    return purchase_order


@router.put("/{purchase_order_id}")
def update_purchase_order(
    purchase_order_id: str,
    update_data: PurchaseOrderUpdate,
):
    try:
        purchase_order = purchase_order_service.update_purchase_order(
            purchase_order_id,
            update_data,
        )

        return purchase_order

    except ValueError as exc:
        if str(exc) == "Purchase Order not found.":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=str(exc),
            ) from exc

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
