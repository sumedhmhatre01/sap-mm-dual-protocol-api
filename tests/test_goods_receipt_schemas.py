import pytest
from pydantic import ValidationError

from app.schemas.goods_receipt import (
    GoodsReceiptCreate,
    GoodsReceiptItemCreate,
)


def valid_goods_receipt_data():

    return {
        "purchase_order_id": "PO-000001",
        "received_by": "John",
        "posting_date": "2026-12-04",
        "delivery_note": "DN-1001",
        "description": "Initial goods receipt",
        "items": [
            {
                "material_code": "RM-1001",
                "quantity": 60,
                "storage_location_code": "SL-1000",
                "item_text": "Raw material received",
            }
        ],
    }


def test_valid_goods_receipt_creation():

    receipt = GoodsReceiptCreate(**valid_goods_receipt_data())

    assert receipt.purchase_order_id == "PO-000001"
    assert receipt.received_by == "John"
    assert len(receipt.items) == 1


def test_goods_receipt_requires_purchase_order_id():

    data = valid_goods_receipt_data()
    data.pop("purchase_order_id")

    with pytest.raises(ValidationError):
        GoodsReceiptCreate(**data)


def test_goods_receipt_requires_received_by():

    data = valid_goods_receipt_data()
    data.pop("received_by")

    with pytest.raises(ValidationError):
        GoodsReceiptCreate(**data)


def test_goods_receipt_requires_posting_date():

    data = valid_goods_receipt_data()
    data.pop("posting_date")

    with pytest.raises(ValidationError):
        GoodsReceiptCreate(**data)


def test_goods_receipt_requires_at_least_one_item():

    data = valid_goods_receipt_data()
    data["items"] = []

    with pytest.raises(ValidationError):
        GoodsReceiptCreate(**data)


def test_goods_receipt_item_requires_material_code():

    with pytest.raises(ValidationError):
        GoodsReceiptItemCreate(quantity=10)


def test_goods_receipt_item_requires_positive_quantity():

    with pytest.raises(ValidationError):
        GoodsReceiptItemCreate(material_code="RM-1001", quantity=0)


def test_goods_receipt_item_rejects_negative_quantity():

    with pytest.raises(ValidationError):
        GoodsReceiptItemCreate(material_code="RM-1001", quantity=-10)


def test_goods_receipt_item_rejects_unknown_fields():

    with pytest.raises(ValidationError):
        GoodsReceiptItemCreate(
            material_code="RM-1001", quantity=10, unknown_field="invalid"
        )


def test_goods_receipt_rejects_unknown_fields():

    data = valid_goods_receipt_data()
    data["unknown_field"] = "invalid"

    with pytest.raises(ValidationError):
        GoodsReceiptCreate(**data)


def test_goods_receipt_allows_optional_fields_to_be_omitted():

    receipt = GoodsReceiptCreate(
        purchase_order_id="PO-000001",
        received_by="John",
        posting_date="2026-12-04",
        items=[{"material_code": "RM-1001", "quantity": 20}],
    )

    assert receipt.delivery_note is None
    assert receipt.description is None
    assert receipt.items[0].storage_location_code is None
    assert receipt.items[0].item_text is None
