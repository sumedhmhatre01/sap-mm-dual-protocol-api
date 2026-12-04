from fastapi import APIRouter, HTTPException, status

from app.schemas.goods_movement import GoodsMovementCreate
from app.services.goods_movement_service import GoodsMovementService

router = APIRouter()

goods_movement_service = GoodsMovementService()


@router.get(
    "/GoodsMovements",
    tags=["OData V2 - Goods Movements"],
)
def get_goods_movements():
    movements = goods_movement_service.get_all_goods_movements()
    return {"d": {"results": movements}}


@router.get(
    "/GoodsMovements('{goods_movement_id}')",
    tags=["OData V2 - Goods Movements"],
)
def get_goods_movement_by_id(goods_movement_id: str):
    movement = goods_movement_service.get_goods_movement_by_id(goods_movement_id)

    if movement is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Goods Movement not found.",
        )

    return {"d": movement}


@router.post(
    "/GoodsMovements",
    tags=["OData V2 - Goods Movements"],
    status_code=status.HTTP_201_CREATED,
)
def create_goods_movement(movement_data: GoodsMovementCreate):
    try:
        movement = goods_movement_service.create_goods_movement(movement_data)
        return {"d": movement}

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
