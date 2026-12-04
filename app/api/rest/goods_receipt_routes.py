from fastapi import APIRouter, HTTPException, status

from app.schemas.goods_receipt import GoodsReceiptCreate
from app.services.goods_receipt_service import GoodsReceiptService

router = APIRouter(
    prefix="/goods-receipts",
    tags=["Goods Receipts"],
)

goods_receipt_service = GoodsReceiptService()


@router.post(
    "/",
    status_code=status.HTTP_201_CREATED,
)
def create_goods_receipt(receipt_data: GoodsReceiptCreate):
    try:
        return goods_receipt_service.create_goods_receipt(receipt_data)

    except ValueError as exc:
        if str(exc) in (
            "Purchase Order not found.",
            "Associated Purchase Requisition not found.",
        ):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=str(exc),
            ) from exc

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc


@router.get("/")
def get_all_goods_receipts():
    return goods_receipt_service.get_all_goods_receipts()


@router.get("/{goods_receipt_id}")
def get_goods_receipt_by_id(goods_receipt_id: str):
    receipt = goods_receipt_service.get_goods_receipt_by_id(goods_receipt_id)

    if receipt is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Goods Receipt '{goods_receipt_id}' not found.",
        )

    return receipt
