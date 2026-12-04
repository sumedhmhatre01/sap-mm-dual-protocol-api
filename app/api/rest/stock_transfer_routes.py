from fastapi import APIRouter, HTTPException, status

from app.schemas.stock_transfer import StockTransferCreate
from app.services.stock_transfer_service import StockTransferService

router = APIRouter(
    prefix="/stock-transfers",
    tags=["Stock Transfers"],
)

stock_transfer_service = StockTransferService()


@router.post(
    "/",
    status_code=status.HTTP_201_CREATED,
)
def create_stock_transfer(transfer_data: StockTransferCreate):
    try:
        return stock_transfer_service.create_stock_transfer(transfer_data)

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc


@router.get("/")
def get_all_stock_transfers():
    return stock_transfer_service.get_all_stock_transfers()


@router.get("/{transfer_id}")
def get_stock_transfer_by_id(transfer_id: str):
    transfer = stock_transfer_service.get_stock_transfer_by_id(transfer_id)

    if transfer is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Stock Transfer '{transfer_id}' not found.",
        )

    return transfer
