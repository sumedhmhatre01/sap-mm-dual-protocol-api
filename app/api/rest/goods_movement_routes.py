from fastapi import APIRouter, HTTPException, status

from app.schemas.goods_movement import GoodsMovementCreate
from app.services.goods_movement_service import GoodsMovementService

router = APIRouter(
    prefix="/goods-movements",
    tags=["Goods Movements"],
)

goods_movement_service = GoodsMovementService()


@router.post(
    "/",
    status_code=status.HTTP_201_CREATED,
)
def create_goods_movement(movement_data: GoodsMovementCreate):
    try:
        return goods_movement_service.create_goods_movement(movement_data)

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc


@router.get("/")
def get_all_goods_movements():
    return goods_movement_service.get_all_goods_movements()


@router.get("/{movement_id}")
def get_goods_movement_by_id(movement_id: str):
    movement = goods_movement_service.get_goods_movement_by_id(movement_id)

    if movement is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Goods Movement '{movement_id}' not found.",
        )

    return movement
