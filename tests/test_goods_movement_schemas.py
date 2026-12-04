import pytest
from pydantic import ValidationError

from app.schemas import GoodsMovementCreate


def valid_goods_movement_data():
    return {
        "movement_type": "GOODS_ISSUE",
        "movement_date": "2026-12-04",
        "reference_document": "REF-1001",
        "performed_by": "John",
        "description": "Material issued for production",
        "material_code": "RM-1001",
        "plant_code": "PLANT-1000",
        "storage_location_code": "SL-1000",
        "quantity": 10,
        "unit": "KG",
    }


def test_create_valid_goods_movement():

    movement = GoodsMovementCreate(**valid_goods_movement_data())

    assert movement.movement_type == "GOODS_ISSUE"
    assert movement.material_code == "RM-1001"
    assert movement.quantity == 10


def test_movement_type_is_required():

    data = valid_goods_movement_data()
    data.pop("movement_type")

    with pytest.raises(ValidationError):
        GoodsMovementCreate(**data)


def test_material_code_is_required():

    data = valid_goods_movement_data()
    data.pop("material_code")

    with pytest.raises(ValidationError):
        GoodsMovementCreate(**data)


def test_quantity_must_be_positive():

    data = valid_goods_movement_data()
    data["quantity"] = 0

    with pytest.raises(ValidationError):
        GoodsMovementCreate(**data)


def test_negative_quantity_is_rejected():

    data = valid_goods_movement_data()
    data["quantity"] = -10

    with pytest.raises(ValidationError):
        GoodsMovementCreate(**data)


def test_invalid_movement_date_is_rejected():

    data = valid_goods_movement_data()
    data["movement_date"] = "invalid-date"

    with pytest.raises(ValidationError):
        GoodsMovementCreate(**data)


def test_unknown_fields_are_rejected():

    data = valid_goods_movement_data()
    data["unexpected_field"] = "value"

    with pytest.raises(ValidationError):
        GoodsMovementCreate(**data)


def test_optional_fields_can_be_omitted():

    data = valid_goods_movement_data()
    data.pop("reference_document")
    data.pop("description")

    movement = GoodsMovementCreate(**data)

    assert movement.reference_document is None
    assert movement.description is None


def test_nan_quantity_is_rejected():

    data = valid_goods_movement_data()
    data["quantity"] = float("nan")

    with pytest.raises(ValidationError):
        GoodsMovementCreate(**data)
