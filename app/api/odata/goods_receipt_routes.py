
from fastapi import APIRouter, HTTPException, status

from app.schemas.goods_receipt import GoodsReceiptCreate
from app.services.goods_receipt_service import GoodsReceiptService


router = APIRouter()

goods_receipt_service = GoodsReceiptService()


@router.get(
    "/GoodsReceipts",
    tags=["OData V2 - Goods Receipts"],
)
def get_goods_receipts():

    goods_receipts = goods_receipt_service.get_all_goods_receipts()

    return {
        "d": {
            "results": goods_receipts
        }
    }


@router.get(
    "/GoodsReceipts('{goods_receipt_id}')",
    tags=["OData V2 - Goods Receipts"],
)
def get_goods_receipt_by_id(goods_receipt_id: str):

    goods_receipt = goods_receipt_service.get_goods_receipt_by_id(
        goods_receipt_id
    )

    if goods_receipt is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Goods Receipt not found.",
        )

    return {
        "d": goods_receipt
    }


@router.post(
    "/GoodsReceipts",
    tags=["OData V2 - Goods Receipts"],
    status_code=status.HTTP_201_CREATED,
)
def create_goods_receipt(receipt_data: GoodsReceiptCreate):

    try:
        goods_receipt = goods_receipt_service.create_goods_receipt(
            receipt_data
        )

        return {
            "d": goods_receipt
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
