from fastapi import APIRouter, Depends

from app.security.api_key import verify_api_key

from app.api.odata.metadata import router as metadata_router
from app.api.odata.material_routes import router as material_router
from app.api.odata.vendor_routes import router as vendor_router
from app.api.odata.purchase_requisition_routes import (
    router as purchase_requisition_router,
)
from app.api.odata.purchase_order_routes import (
    router as purchase_order_router,
)
from app.api.odata.goods_receipt_routes import (
    router as goods_receipt_router,
)
from app.api.odata.inventory_routes import router as inventory_router
from app.api.odata.goods_movement_routes import (
    router as goods_movement_router,
)
from app.api.odata.stock_transfer_routes import (
    router as stock_transfer_router,
)

odata_router = APIRouter(dependencies=[Depends(verify_api_key)])

# Register OData metadata endpoint
odata_router.include_router(metadata_router)

# Register OData entity endpoints
odata_router.include_router(material_router)
odata_router.include_router(vendor_router)
odata_router.include_router(purchase_requisition_router)
odata_router.include_router(purchase_order_router)
odata_router.include_router(goods_receipt_router)
odata_router.include_router(inventory_router)
odata_router.include_router(goods_movement_router)
odata_router.include_router(stock_transfer_router)


@odata_router.get("/", tags=["OData V2"])
def odata_service_root():
    return {
        "d": {
            "EntitySets": [
                "Materials",
                "Vendors",
                "PurchaseRequisitions",
                "PurchaseOrders",
                "GoodsReceipts",
                "Inventory",
                "GoodsMovements",
                "StockTransfers",
            ]
        }
    }
