from fastapi import APIRouter, HTTPException, status

from app.schemas.stock_transfer import StockTransferCreate
from app.services.stock_transfer_service import StockTransferService

router = APIRouter()

stock_transfer_service = StockTransferService()


@router.get(
    "/StockTransfers",
    tags=["OData V2 - Stock Transfers"],
)
def get_stock_transfers():
    transfers = stock_transfer_service.get_all_stock_transfers()
    return {"d": {"results": transfers}}


@router.get(
    "/StockTransfers('{stock_transfer_id}')",
    tags=["OData V2 - Stock Transfers"],
)
def get_stock_transfer_by_id(stock_transfer_id: str):
    transfer = stock_transfer_service.get_stock_transfer_by_id(stock_transfer_id)

    if transfer is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Stock Transfer not found.",
        )

    return {"d": transfer}


@router.post(
    "/StockTransfers",
    tags=["OData V2 - Stock Transfers"],
    status_code=status.HTTP_201_CREATED,
)
def create_stock_transfer(transfer_data: StockTransferCreate):
    try:
        transfer = stock_transfer_service.create_stock_transfer(transfer_data)
        return {"d": transfer}

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
