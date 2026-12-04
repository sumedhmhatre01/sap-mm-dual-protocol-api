from fastapi import APIRouter, Depends

from app.security.api_key import verify_api_key

from app.api.rest.material_routes import router as material_router
from app.api.rest.vendor_routes import router as vendor_router
from app.api.rest.purchase_requisition_routes import (
    router as purchase_requisition_router,
)
from app.api.rest.purchase_order_routes import (
    router as purchase_order_router,
)
from app.api.rest.goods_receipt_routes import (
    router as goods_receipt_router,
)
from app.api.rest.inventory_routes import router as inventory_router
from app.api.rest.goods_movement_routes import (
    router as goods_movement_router,
)
from app.api.rest.stock_transfer_routes import (
    router as stock_transfer_router,
)

rest_router = APIRouter(dependencies=[Depends(verify_api_key)])

rest_router.include_router(material_router)
rest_router.include_router(vendor_router)
rest_router.include_router(purchase_requisition_router)
rest_router.include_router(purchase_order_router)
rest_router.include_router(goods_receipt_router)
rest_router.include_router(inventory_router)
rest_router.include_router(goods_movement_router)
rest_router.include_router(stock_transfer_router)


@rest_router.get("/", tags=["REST API"])
def rest_api_root():
    return {
        "message": "SAP MM REST API",
        "version": "v1",
        "status": "active",
    }
