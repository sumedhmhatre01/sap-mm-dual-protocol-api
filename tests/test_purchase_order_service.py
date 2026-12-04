import pytest

from app.config import settings
from app.schemas.material import MaterialCreate, MaterialUpdate
from app.schemas.vendor import VendorCreate, VendorUpdate
from app.schemas.purchase_requisition import PurchaseRequisitionCreate
from app.schemas.purchase_order import (
    PurchaseOrderCreate,
    PurchaseOrderUpdate,
)
from app.services.material_service import MaterialService
from app.services.vendor_service import VendorService
from app.services.purchase_requisition_service import (
    PurchaseRequisitionService,
)
from app.services.purchase_order_service import PurchaseOrderService
from app.storage import JSONStorageManager


@pytest.fixture
def purchase_order_environment(tmp_path, monkeypatch):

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

    material_service = MaterialService()

    material = material_service.create_material(
        MaterialCreate(
            material_code="RM-1001",
            material_name="Raw Material",
            material_type="ROH",
            base_unit="KG",
        )
    )

    vendor_service = VendorService()

    vendor = vendor_service.create_vendor(
        VendorCreate(
            vendor_code="VEND-1001",
            vendor_name="ABC Suppliers",
            email="abc@example.com",
        )
    )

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

    po_service = PurchaseOrderService()

    return {
        "storage": storage,
        "material_service": material_service,
        "material": material,
        "vendor_service": vendor_service,
        "vendor": vendor,
        "pr_service": pr_service,
        "requisition": requisition,
        "po_service": po_service,
    }


def create_purchase_order_data(environment, **overrides):

    data = {
        "purchase_requisition_id": environment["requisition"][
            "purchase_requisition_id"
        ],
        "vendor_code": "VEND-1001",
        "purchasing_organization": "1000",
        "purchasing_group": "001",
        "company_code": "1000",
        "order_date": "2026-12-04",
        "delivery_date": "2026-12-20",
        "currency": "INR",
        "description": "Test Purchase Order",
        "items": [
            {
                "material_code": "RM-1001",
                "quantity": 50,
                "unit": "KG",
                "unit_price": 100,
            }
        ],
    }

    data.update(overrides)

    return PurchaseOrderCreate(**data)


def test_create_purchase_order(purchase_order_environment):

    environment = purchase_order_environment

    result = environment["po_service"].create_purchase_order(
        create_purchase_order_data(environment)
    )

    assert result["purchase_order_id"] == "PO-000001"
    assert result["status"] == "OPEN"
    assert result["vendor_code"] == "VEND-1001"
    assert result["purchase_requisition_id"] == (
        environment["requisition"]["purchase_requisition_id"]
    )


def test_generate_sequential_purchase_order_ids(purchase_order_environment):

    environment = purchase_order_environment
    service = environment["po_service"]

    first = service.create_purchase_order(create_purchase_order_data(environment))

    second = service.create_purchase_order(create_purchase_order_data(environment))

    assert first["purchase_order_id"] == "PO-000001"
    assert second["purchase_order_id"] == "PO-000002"


def test_reject_missing_purchase_requisition(purchase_order_environment):

    environment = purchase_order_environment

    data = create_purchase_order_data(environment, purchase_requisition_id="PR-999999")

    with pytest.raises(ValueError, match="Purchase Requisition not found"):
        environment["po_service"].create_purchase_order(data)


def test_reject_unapproved_purchase_requisition(purchase_order_environment):

    environment = purchase_order_environment

    requisition = environment["requisition"].copy()
    requisition["status"] = "PENDING"

    environment["storage"].write_json("purchase_requisitions.json", [requisition])

    data = create_purchase_order_data(environment)

    with pytest.raises(ValueError, match="approved Purchase Requisition"):
        environment["po_service"].create_purchase_order(data)


def test_reject_missing_vendor(purchase_order_environment):

    environment = purchase_order_environment

    data = create_purchase_order_data(environment, vendor_code="VEND-9999")

    with pytest.raises(ValueError, match="Vendor not found"):
        environment["po_service"].create_purchase_order(data)


def test_reject_inactive_vendor(purchase_order_environment):

    environment = purchase_order_environment

    vendor = environment["vendor"]

    environment["vendor_service"].update_vendor(
        vendor["vendor_id"], VendorUpdate(status="INACTIVE")
    )

    data = create_purchase_order_data(environment)

    with pytest.raises(ValueError, match="Vendor is not active"):
        environment["po_service"].create_purchase_order(data)


def test_reject_missing_material(purchase_order_environment):

    environment = purchase_order_environment

    data = create_purchase_order_data(
        environment,
        items=[
            {
                "material_code": "RM-9999",
                "quantity": 50,
                "unit": "KG",
                "unit_price": 100,
            }
        ],
    )

    with pytest.raises(ValueError, match="Material RM-9999 not found"):
        environment["po_service"].create_purchase_order(data)


def test_reject_inactive_material(purchase_order_environment):

    environment = purchase_order_environment

    material = environment["material"]

    environment["material_service"].update_material(
        material["material_id"], MaterialUpdate(status="INACTIVE")
    )

    data = create_purchase_order_data(environment)

    with pytest.raises(ValueError, match="Material RM-1001 is inactive"):
        environment["po_service"].create_purchase_order(data)


def test_reject_material_unit_mismatch(purchase_order_environment):

    environment = purchase_order_environment

    data = create_purchase_order_data(
        environment,
        items=[
            {
                "material_code": "RM-1001",
                "quantity": 50,
                "unit": "EA",
                "unit_price": 100,
            }
        ],
    )

    with pytest.raises(ValueError, match="Unit mismatch"):
        environment["po_service"].create_purchase_order(data)


def test_reject_quantity_exceeding_approved_pr(purchase_order_environment):

    environment = purchase_order_environment

    data = create_purchase_order_data(
        environment,
        items=[
            {
                "material_code": "RM-1001",
                "quantity": 150,
                "unit": "KG",
                "unit_price": 100,
            }
        ],
    )

    with pytest.raises(ValueError, match="Total ordered quantity exceeds approved PR"):
        environment["po_service"].create_purchase_order(data)


def test_reject_cumulative_quantity_exceeding_approved_pr(purchase_order_environment):

    environment = purchase_order_environment
    service = environment["po_service"]

    first_order = create_purchase_order_data(
        environment,
        items=[
            {
                "material_code": "RM-1001",
                "quantity": 60,
                "unit": "KG",
                "unit_price": 100,
            }
        ],
    )

    service.create_purchase_order(first_order)

    second_order = create_purchase_order_data(
        environment,
        items=[
            {
                "material_code": "RM-1001",
                "quantity": 50,
                "unit": "KG",
                "unit_price": 100,
            }
        ],
    )

    with pytest.raises(ValueError, match="Total ordered quantity exceeds approved PR"):
        service.create_purchase_order(second_order)


def test_calculate_item_and_order_total(purchase_order_environment):

    environment = purchase_order_environment

    data = create_purchase_order_data(
        environment,
        items=[
            {
                "material_code": "RM-1001",
                "quantity": 50,
                "unit": "KG",
                "unit_price": 100,
            },
            {
                "material_code": "RM-1001",
                "quantity": 25,
                "unit": "KG",
                "unit_price": 120,
            },
        ],
    )

    result = environment["po_service"].create_purchase_order(data)

    assert result["items"][0]["total_price"] == 5000
    assert result["items"][1]["total_price"] == 3000
    assert result["total_amount"] == 8000


def test_reject_delivery_date_before_order_date(purchase_order_environment):

    environment = purchase_order_environment

    data = create_purchase_order_data(
        environment, order_date="2026-12-20", delivery_date="2026-12-10"
    )

    with pytest.raises(
        ValueError, match="Delivery date cannot be earlier than order date"
    ):
        environment["po_service"].create_purchase_order(data)


def test_get_purchase_order_by_id(purchase_order_environment):

    environment = purchase_order_environment

    created = environment["po_service"].create_purchase_order(
        create_purchase_order_data(environment)
    )

    result = environment["po_service"].get_purchase_order_by_id(
        created["purchase_order_id"]
    )

    assert result["purchase_order_id"] == created["purchase_order_id"]


def test_update_open_purchase_order(purchase_order_environment):

    environment = purchase_order_environment
    service = environment["po_service"]

    created = service.create_purchase_order(create_purchase_order_data(environment))

    update_data = PurchaseOrderUpdate(
        delivery_date="2026-12-25", description="Updated delivery date"
    )

    result = service.update_purchase_order(created["purchase_order_id"], update_data)

    assert result["delivery_date"] == "2026-12-25"
    assert result["description"] == "Updated delivery date"
    assert result["updated_at"] is not None


def test_reject_update_of_non_open_purchase_order(purchase_order_environment):

    environment = purchase_order_environment
    service = environment["po_service"]

    created = service.create_purchase_order(create_purchase_order_data(environment))

    created["status"] = "CLOSED"

    environment["storage"].write_json("purchase_orders.json", [created])

    with pytest.raises(ValueError, match="Only OPEN Purchase Orders"):
        service.update_purchase_order(
            created["purchase_order_id"],
            PurchaseOrderUpdate(description="Attempted update"),
        )
