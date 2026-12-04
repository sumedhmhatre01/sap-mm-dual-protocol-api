import pytest
from pydantic import ValidationError

from app.schemas.purchase_requisition import (
    PurchaseRequisitionCreate,
    PurchaseRequisitionUpdate,
)

from app.schemas.purchase_order import (
    PurchaseOrderCreate,
    PurchaseOrderUpdate,
)


def test_valid_purchase_requisition_creation():
    pr = PurchaseRequisitionCreate(
        requested_by="John",
        plant_code="PLANT-1000",
        required_date="2026-12-20",
        description="Raw material requirement",
        items=[{"material_code": "RM-1001", "quantity": 100, "unit": "KG"}],
    )

    assert pr.requisition_type == "NB"
    assert pr.requested_by == "John"
    assert len(pr.items) == 1


def test_purchase_requisition_requires_at_least_one_item():
    with pytest.raises(ValidationError):
        PurchaseRequisitionCreate(
            requested_by="John",
            plant_code="PLANT-1000",
            required_date="2026-12-20",
            items=[],
        )


def test_purchase_requisition_rejects_zero_quantity():
    with pytest.raises(ValidationError):
        PurchaseRequisitionCreate(
            requested_by="John",
            plant_code="PLANT-1000",
            required_date="2026-12-20",
            items=[{"material_code": "RM-1001", "quantity": 0, "unit": "KG"}],
        )


def test_purchase_requisition_update_rejects_unexpected_fields():
    with pytest.raises(ValidationError):
        PurchaseRequisitionUpdate(status="APPROVED")


def test_valid_purchase_order_creation():
    po = PurchaseOrderCreate(
        purchase_requisition_id="PR-000001",
        vendor_code="V1001",
        purchasing_organization="PO-1000",
        purchasing_group="PG-001",
        company_code="CC-1000",
        order_date="2026-12-04",
        delivery_date="2026-12-20",
        currency="INR",
        items=[
            {
                "material_code": "RM-1001",
                "quantity": 100,
                "unit": "KG",
                "unit_price": 50,
            }
        ],
    )

    assert po.currency == "INR"
    assert po.vendor_code == "V1001"
    assert len(po.items) == 1


def test_purchase_order_requires_at_least_one_item():
    with pytest.raises(ValidationError):
        PurchaseOrderCreate(
            purchase_requisition_id="PR-000001",
            vendor_code="V1001",
            purchasing_organization="PO-1000",
            purchasing_group="PG-001",
            company_code="CC-1000",
            order_date="2026-12-04",
            delivery_date="2026-12-20",
            items=[],
        )


def test_purchase_order_rejects_negative_quantity():
    with pytest.raises(ValidationError):
        PurchaseOrderCreate(
            purchase_requisition_id="PR-000001",
            vendor_code="V1001",
            purchasing_organization="PO-1000",
            purchasing_group="PG-001",
            company_code="CC-1000",
            order_date="2026-12-04",
            delivery_date="2026-12-20",
            items=[
                {
                    "material_code": "RM-1001",
                    "quantity": -10,
                    "unit": "KG",
                    "unit_price": 50,
                }
            ],
        )


def test_purchase_order_rejects_negative_unit_price():
    with pytest.raises(ValidationError):
        PurchaseOrderCreate(
            purchase_requisition_id="PR-000001",
            vendor_code="V1001",
            purchasing_organization="PO-1000",
            purchasing_group="PG-001",
            company_code="CC-1000",
            order_date="2026-12-04",
            delivery_date="2026-12-20",
            items=[
                {
                    "material_code": "RM-1001",
                    "quantity": 10,
                    "unit": "KG",
                    "unit_price": -50,
                }
            ],
        )


def test_purchase_order_update_rejects_unexpected_fields():
    with pytest.raises(ValidationError):
        PurchaseOrderUpdate(status="RELEASED")


def test_purchase_order_currency_must_have_three_characters():
    with pytest.raises(ValidationError):
        PurchaseOrderCreate(
            purchase_requisition_id="PR-000001",
            vendor_code="V1001",
            purchasing_organization="PO-1000",
            purchasing_group="PG-001",
            company_code="CC-1000",
            order_date="2026-12-04",
            delivery_date="2026-12-20",
            currency="RUPEES",
            items=[
                {
                    "material_code": "RM-1001",
                    "quantity": 10,
                    "unit": "KG",
                    "unit_price": 50,
                }
            ],
        )
