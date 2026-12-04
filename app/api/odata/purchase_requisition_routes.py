from fastapi import APIRouter, HTTPException, status

from app.schemas.purchase_requisition import (
    PurchaseRequisitionCreate,
    PurchaseRequisitionUpdate,
)
from app.services.purchase_requisition_service import (
    PurchaseRequisitionService,
)

router = APIRouter()

requisition_service = PurchaseRequisitionService()


@router.get(
    "/PurchaseRequisitions",
    tags=["OData V2 - Purchase Requisitions"],
)
def get_purchase_requisitions():

    requisitions = requisition_service.get_all_purchase_requisitions()

    return {"d": {"results": requisitions}}


@router.get(
    "/PurchaseRequisitions('{requisition_id}')",
    tags=["OData V2 - Purchase Requisitions"],
)
def get_purchase_requisition_by_id(requisition_id: str):

    requisition = requisition_service.get_purchase_requisition_by_id(requisition_id)

    if requisition is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Purchase requisition not found.",
        )

    return {"d": requisition}


@router.post(
    "/PurchaseRequisitions",
    tags=["OData V2 - Purchase Requisitions"],
    status_code=status.HTTP_201_CREATED,
)
def create_purchase_requisition(
    requisition_data: PurchaseRequisitionCreate,
):

    try:
        requisition = requisition_service.create_purchase_requisition(requisition_data)

        return {"d": requisition}

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc


@router.put(
    "/PurchaseRequisitions('{requisition_id}')",
    tags=["OData V2 - Purchase Requisitions"],
)
def update_purchase_requisition(
    requisition_id: str,
    update_data: PurchaseRequisitionUpdate,
):

    try:
        requisition = requisition_service.update_purchase_requisition(
            requisition_id,
            update_data,
        )

        if requisition is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Purchase requisition not found.",
            )

        return {"d": requisition}

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc


@router.delete(
    "/PurchaseRequisitions('{requisition_id}')",
    tags=["OData V2 - Purchase Requisitions"],
)
def delete_purchase_requisition(requisition_id: str):

    try:
        requisition = requisition_service.delete_purchase_requisition(requisition_id)

        if requisition is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Purchase requisition not found.",
            )

        return {
            "d": {
                "message": "Purchase requisition deleted successfully.",
                "purchase_requisition_id": requisition_id,
            }
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
