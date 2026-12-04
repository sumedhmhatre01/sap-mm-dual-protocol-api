from fastapi import APIRouter, Query

from app.services.goods_receipt_service import GoodsReceiptService

router = APIRouter()

goods_receipt_service = GoodsReceiptService()


@router.get("/Inventory", tags=["OData V2 - Inventory"])
def get_inventory(material_code: str | None = Query(default=None)):

    if material_code:
        inventory = goods_receipt_service.get_inventory_by_material(material_code)
    else:
        inventory = goods_receipt_service.get_inventory()

    return {"d": {"results": inventory}}
