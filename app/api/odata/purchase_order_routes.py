from fastapi import APIRouter, HTTPException, status

from app.schemas.purchase_order import (
    PurchaseOrderCreate,
    PurchaseOrderUpdate,
)
from app.services.purchase_order_service import PurchaseOrderService

router = APIRouter()

purchase_order_service = PurchaseOrderService()


@router.get(
    "/PurchaseOrders",
    tags=["OData V2 - Purchase Orders"],
)
def get_purchase_orders():

    purchase_orders = purchase_order_service.get_all_purchase_orders()

    return {"d": {"results": purchase_orders}}


@router.get(
    "/PurchaseOrders('{purchase_order_id}')",
    tags=["OData V2 - Purchase Orders"],
)
def get_purchase_order_by_id(purchase_order_id: str):

    purchase_order = purchase_order_service.get_purchase_order_by_id(purchase_order_id)

    if purchase_order is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Purchase Order not found.",
        )

    return {"d": purchase_order}


@router.post(
    "/PurchaseOrders",
    tags=["OData V2 - Purchase Orders"],
    status_code=status.HTTP_201_CREATED,
)
def create_purchase_order(order_data: PurchaseOrderCreate):

    try:
        purchase_order = purchase_order_service.create_purchase_order(order_data)

        return {"d": purchase_order}

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc


@router.put(
    "/PurchaseOrders('{purchase_order_id}')",
    tags=["OData V2 - Purchase Orders"],
)
def update_purchase_order(
    purchase_order_id: str,
    update_data: PurchaseOrderUpdate,
):

    try:
        purchase_order = purchase_order_service.update_purchase_order(
            purchase_order_id,
            update_data,
        )

        if purchase_order is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Purchase Order not found.",
            )

        return {"d": purchase_order}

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


@router.delete(
    "/PurchaseOrders('{purchase_order_id}')",
    tags=["OData V2 - Purchase Orders"],
)
def delete_purchase_order(purchase_order_id: str):

    try:
        deleted_order = purchase_order_service.delete_purchase_order(purchase_order_id)

        if deleted_order is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Purchase Order not found.",
            )

        return {
            "d": {
                "message": "Purchase Order deleted successfully.",
                "purchase_order_id": purchase_order_id,
            }
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
