from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

from app.schemas.purchase_requisition import (
    PurchaseRequisitionCreate,
    PurchaseRequisitionUpdate,
)
from app.services.purchase_requisition_service import (
    PurchaseRequisitionService,
)

router = APIRouter(
    prefix="/purchase-requisitions",
    tags=["Purchase Requisitions"],
)

requisition_service = PurchaseRequisitionService()


class PurchaseRequisitionApproval(BaseModel):
    approved_by: str = Field(min_length=1)


class PurchaseRequisitionRejection(BaseModel):
    rejected_by: str = Field(min_length=1)
    reason: str = Field(min_length=1)


@router.post(
    "/",
    status_code=status.HTTP_201_CREATED,
)
def create_purchase_requisition(
    requisition_data: PurchaseRequisitionCreate,
):
    try:
        return requisition_service.create_purchase_requisition(requisition_data)

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc


@router.get("/")
def get_all_purchase_requisitions():
    return requisition_service.get_all_purchase_requisitions()


@router.get("/{requisition_id}")
def get_purchase_requisition_by_id(requisition_id: str):
    requisition = requisition_service.get_purchase_requisition_by_id(requisition_id)

    if requisition is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Purchase requisition '{requisition_id}' not found.",
        )

    return requisition


@router.put("/{requisition_id}")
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
                detail=f"Purchase requisition '{requisition_id}' not found.",
            )

        return requisition

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc


@router.post("/{requisition_id}/approve")
def approve_purchase_requisition(
    requisition_id: str,
    approval_data: PurchaseRequisitionApproval,
):
    try:
        requisition = requisition_service.approve_purchase_requisition(
            requisition_id,
            approval_data.approved_by,
        )

        if requisition is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Purchase requisition '{requisition_id}' not found.",
            )

        return requisition

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc


@router.post("/{requisition_id}/reject")
def reject_purchase_requisition(
    requisition_id: str,
    rejection_data: PurchaseRequisitionRejection,
):
    try:
        requisition = requisition_service.reject_purchase_requisition(
            requisition_id,
            rejection_data.rejected_by,
            rejection_data.reason,
        )

        if requisition is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Purchase requisition '{requisition_id}' not found.",
            )

        return requisition

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
