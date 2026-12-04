from fastapi import APIRouter

from app.services.goods_receipt_service import GoodsReceiptService

router = APIRouter(
    prefix="/inventory",
    tags=["Inventory"],
)

goods_receipt_service = GoodsReceiptService()


@router.get("/")
def get_all_inventory():
    return goods_receipt_service.get_inventory()


@router.get("/material/{material_code}")
def get_inventory_by_material(material_code: str):
    return goods_receipt_service.get_inventory_by_material(material_code)
