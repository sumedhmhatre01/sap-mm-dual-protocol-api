import pytest

from app.config import settings
from app.schemas.material import MaterialCreate, MaterialUpdate
from app.schemas.vendor import VendorCreate
from app.schemas.purchase_requisition import PurchaseRequisitionCreate
from app.schemas.purchase_order import PurchaseOrderCreate
from app.schemas.goods_receipt import GoodsReceiptCreate
from app.services.material_service import MaterialService
from app.services.vendor_service import VendorService
from app.services.purchase_requisition_service import (
    PurchaseRequisitionService,
)
from app.services.purchase_order_service import PurchaseOrderService
from app.services.goods_receipt_service import GoodsReceiptService
from app.storage import JSONStorageManager


@pytest.fixture
def goods_receipt_environment(tmp_path, monkeypatch):

    monkeypatch.setattr(settings, "DATA_DIR", tmp_path)

    storage = JSONStorageManager()

    storage.write_json(
        "plants.json",
        [
            {
                "plant_id": "PLANT-ID-001",
                "plant_code": "PLANT-1000",
                "plant_name": "Main Plant",
                "status": "ACTIVE",
            }
        ],
    )

    # Create Material
    material_service = MaterialService()

    material = material_service.create_material(
        MaterialCreate(
            material_code="RM-1001",
            material_name="Raw Material",
            material_type="ROH",
            base_unit="KG",
        )
    )

    # Create Vendor
    vendor_service = VendorService()

    vendor_service.create_vendor(
        VendorCreate(
            vendor_code="VEND-1001",
            vendor_name="ABC Suppliers",
            email="abc@example.com",
        )
    )

    # Create and approve Purchase Requisition
    pr_service = PurchaseRequisitionService()

    requisition = pr_service.create_purchase_requisition(
        PurchaseRequisitionCreate(
            requested_by="John",
            plant_code="PLANT-1000",
            required_date="2026-12-20",
            items=[{"material_code": "RM-1001", "quantity": 100, "unit": "KG"}],
        )
    )

    requisition = pr_service.approve_purchase_requisition(
        requisition["purchase_requisition_id"], "Manager"
    )

    # Create Purchase Order
    po_service = PurchaseOrderService()

    purchase_order = po_service.create_purchase_order(
        PurchaseOrderCreate(
            purchase_requisition_id=requisition["purchase_requisition_id"],
            vendor_code="VEND-1001",
            purchasing_organization="1000",
            purchasing_group="001",
            company_code="1000",
            order_date="2026-12-04",
            delivery_date="2026-12-20",
            currency="INR",
            items=[
                {
                    "material_code": "RM-1001",
                    "quantity": 100,
                    "unit": "KG",
                    "unit_price": 100,
                    "storage_location_code": "SL-1000",
                }
            ],
        )
    )

    gr_service = GoodsReceiptService()

    return {
        "storage": storage,
        "material_service": material_service,
        "material": material,
        "requisition": requisition,
        "purchase_order": purchase_order,
        "po_service": po_service,
        "gr_service": gr_service,
    }


def create_goods_receipt_data(environment, **overrides):

    data = {
        "purchase_order_id": environment["purchase_order"]["purchase_order_id"],
        "received_by": "John",
        "posting_date": "2026-12-04",
        "delivery_note": "DN-1001",
        "description": "Test Goods Receipt",
        "items": [
            {
                "material_code": "RM-1001",
                "quantity": 60,
                "storage_location_code": "SL-1000",
                "item_text": "Raw material received",
            }
        ],
    }

    data.update(overrides)

    return GoodsReceiptCreate(**data)


# --------------------------------------------------
# CREATE GOODS RECEIPT
# --------------------------------------------------


def test_create_goods_receipt(goods_receipt_environment):

    environment = goods_receipt_environment

    result = environment["gr_service"].create_goods_receipt(
        create_goods_receipt_data(environment)
    )

    assert result["goods_receipt_id"] == "GR-000001"
    assert result["purchase_order_id"] == "PO-000001"
    assert result["received_by"] == "John"
    assert result["items"][0]["quantity"] == 60


def test_generate_sequential_goods_receipt_ids(goods_receipt_environment):

    environment = goods_receipt_environment
    service = environment["gr_service"]

    first = service.create_goods_receipt(create_goods_receipt_data(environment))

    second = service.create_goods_receipt(
        create_goods_receipt_data(
            environment,
            items=[
                {
                    "material_code": "RM-1001",
                    "quantity": 40,
                    "storage_location_code": "SL-1000",
                }
            ],
        )
    )

    assert first["goods_receipt_id"] == "GR-000001"
    assert second["goods_receipt_id"] == "GR-000002"


# --------------------------------------------------
# PURCHASE ORDER VALIDATION
# --------------------------------------------------


def test_reject_missing_purchase_order(goods_receipt_environment):

    environment = goods_receipt_environment

    data = create_goods_receipt_data(environment, purchase_order_id="PO-999999")

    with pytest.raises(ValueError, match="Purchase Order not found"):
        environment["gr_service"].create_goods_receipt(data)


def test_reject_invalid_purchase_order_status(goods_receipt_environment):

    environment = goods_receipt_environment

    purchase_order = environment["purchase_order"].copy()
    purchase_order["status"] = "CLOSED"

    environment["storage"].write_json("purchase_orders.json", [purchase_order])

    data = create_goods_receipt_data(environment)

    with pytest.raises(ValueError, match="Goods Receipt is not allowed"):
        environment["gr_service"].create_goods_receipt(data)


# --------------------------------------------------
# MATERIAL VALIDATION
# --------------------------------------------------


def test_reject_material_not_in_purchase_order(goods_receipt_environment):

    environment = goods_receipt_environment

    data = create_goods_receipt_data(
        environment, items=[{"material_code": "RM-9999", "quantity": 20}]
    )

    with pytest.raises(ValueError, match="is not part of the Purchase Order"):
        environment["gr_service"].create_goods_receipt(data)


def test_reject_inactive_material(goods_receipt_environment):

    environment = goods_receipt_environment

    material = environment["material"]

    environment["material_service"].update_material(
        material["material_id"], MaterialUpdate(status="INACTIVE")
    )

    data = create_goods_receipt_data(environment)

    with pytest.raises(ValueError, match="Material RM-1001 is inactive"):
        environment["gr_service"].create_goods_receipt(data)


# --------------------------------------------------
# QUANTITY VALIDATION
# --------------------------------------------------


def test_reject_quantity_exceeding_ordered_quantity(goods_receipt_environment):

    environment = goods_receipt_environment

    data = create_goods_receipt_data(
        environment,
        items=[
            {
                "material_code": "RM-1001",
                "quantity": 110,
                "storage_location_code": "SL-1000",
            }
        ],
    )

    with pytest.raises(ValueError, match="Received quantity exceeds ordered quantity"):
        environment["gr_service"].create_goods_receipt(data)


# --------------------------------------------------
# PARTIAL GOODS RECEIPT
# --------------------------------------------------


def test_partial_goods_receipt_updates_po(goods_receipt_environment):

    environment = goods_receipt_environment

    environment["gr_service"].create_goods_receipt(
        create_goods_receipt_data(environment)
    )

    updated_po = environment["po_service"].get_purchase_order_by_id("PO-000001")

    assert updated_po["status"] == "PARTIALLY_RECEIVED"
    assert updated_po["items"][0]["received_quantity"] == 60
    assert updated_po["items"][0]["remaining_quantity"] == 40


def test_second_receipt_completes_purchase_order(goods_receipt_environment):

    environment = goods_receipt_environment
    service = environment["gr_service"]

    service.create_goods_receipt(create_goods_receipt_data(environment))

    service.create_goods_receipt(
        create_goods_receipt_data(
            environment,
            items=[
                {
                    "material_code": "RM-1001",
                    "quantity": 40,
                    "storage_location_code": "SL-1000",
                }
            ],
        )
    )

    updated_po = environment["po_service"].get_purchase_order_by_id("PO-000001")

    assert updated_po["status"] == "COMPLETED"
    assert updated_po["items"][0]["received_quantity"] == 100
    assert updated_po["items"][0]["remaining_quantity"] == 0


# --------------------------------------------------
# INVENTORY VALIDATION
# --------------------------------------------------


def test_inventory_updated_after_goods_receipt(goods_receipt_environment):

    environment = goods_receipt_environment

    environment["gr_service"].create_goods_receipt(
        create_goods_receipt_data(environment)
    )

    inventory = environment["gr_service"].get_inventory()

    assert len(inventory) == 1
    assert inventory[0]["material_code"] == "RM-1001"
    assert inventory[0]["quantity"] == 60
    assert inventory[0]["plant_code"] == "PLANT-1000"
    assert inventory[0]["storage_location_code"] == "SL-1000"


def test_inventory_accumulates_partial_receipts(goods_receipt_environment):

    environment = goods_receipt_environment
    service = environment["gr_service"]

    service.create_goods_receipt(create_goods_receipt_data(environment))

    service.create_goods_receipt(
        create_goods_receipt_data(
            environment,
            items=[
                {
                    "material_code": "RM-1001",
                    "quantity": 40,
                    "storage_location_code": "SL-1000",
                }
            ],
        )
    )

    inventory = service.get_inventory()

    assert len(inventory) == 1
    assert inventory[0]["quantity"] == 100


# --------------------------------------------------
# RETRIEVAL
# --------------------------------------------------


def test_get_all_goods_receipts(goods_receipt_environment):

    environment = goods_receipt_environment
    service = environment["gr_service"]

    service.create_goods_receipt(create_goods_receipt_data(environment))

    receipts = service.get_all_goods_receipts()

    assert len(receipts) == 1
    assert receipts[0]["goods_receipt_id"] == "GR-000001"


def test_get_goods_receipt_by_id(goods_receipt_environment):

    environment = goods_receipt_environment
    service = environment["gr_service"]

    created = service.create_goods_receipt(create_goods_receipt_data(environment))

    result = service.get_goods_receipt_by_id(created["goods_receipt_id"])

    assert result["goods_receipt_id"] == created["goods_receipt_id"]


def test_get_inventory_by_material(goods_receipt_environment):

    environment = goods_receipt_environment
    service = environment["gr_service"]

    service.create_goods_receipt(create_goods_receipt_data(environment))

    inventory = service.get_inventory_by_material("RM-1001")

    assert len(inventory) == 1
    assert inventory[0]["quantity"] == 60
