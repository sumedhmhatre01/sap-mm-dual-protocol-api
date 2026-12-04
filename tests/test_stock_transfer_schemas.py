import pytest
from pydantic import ValidationError

from app.schemas import StockTransferCreate


def valid_stock_transfer_data():
    return {
        "transfer_date": "2026-12-04",
        "material_code": "RM-1001",
        "source_plant_code": "PLANT-1000",
        "source_storage_location_code": "SL-1000",
        "destination_plant_code": "PLANT-2000",
        "destination_storage_location_code": "SL-2000",
        "quantity": 20,
        "unit": "KG",
        "transferred_by": "John",
        "reference_document": "TR-1001",
        "description": "Plant-to-plant stock transfer",
    }


def test_create_valid_stock_transfer():

    transfer = StockTransferCreate(**valid_stock_transfer_data())

    assert transfer.material_code == "RM-1001"
    assert transfer.source_plant_code == "PLANT-1000"
    assert transfer.destination_plant_code == "PLANT-2000"
    assert transfer.quantity == 20


def test_transfer_date_is_required():

    data = valid_stock_transfer_data()
    data.pop("transfer_date")

    with pytest.raises(ValidationError):
        StockTransferCreate(**data)


def test_material_code_is_required():

    data = valid_stock_transfer_data()
    data.pop("material_code")

    with pytest.raises(ValidationError):
        StockTransferCreate(**data)


def test_source_plant_is_required():

    data = valid_stock_transfer_data()
    data.pop("source_plant_code")

    with pytest.raises(ValidationError):
        StockTransferCreate(**data)


def test_destination_plant_is_required():

    data = valid_stock_transfer_data()
    data.pop("destination_plant_code")

    with pytest.raises(ValidationError):
        StockTransferCreate(**data)


def test_source_storage_location_is_required():

    data = valid_stock_transfer_data()
    data.pop("source_storage_location_code")

    with pytest.raises(ValidationError):
        StockTransferCreate(**data)


def test_destination_storage_location_is_required():

    data = valid_stock_transfer_data()
    data.pop("destination_storage_location_code")

    with pytest.raises(ValidationError):
        StockTransferCreate(**data)


def test_quantity_must_be_positive():

    data = valid_stock_transfer_data()
    data["quantity"] = 0

    with pytest.raises(ValidationError):
        StockTransferCreate(**data)


def test_negative_quantity_is_rejected():

    data = valid_stock_transfer_data()
    data["quantity"] = -20

    with pytest.raises(ValidationError):
        StockTransferCreate(**data)


def test_invalid_transfer_date_is_rejected():

    data = valid_stock_transfer_data()
    data["transfer_date"] = "invalid-date"

    with pytest.raises(ValidationError):
        StockTransferCreate(**data)


def test_unknown_fields_are_rejected():

    data = valid_stock_transfer_data()
    data["unexpected_field"] = "value"

    with pytest.raises(ValidationError):
        StockTransferCreate(**data)


def test_optional_fields_can_be_omitted():

    data = valid_stock_transfer_data()
    data.pop("reference_document")
    data.pop("description")

    transfer = StockTransferCreate(**data)

    assert transfer.reference_document is None
    assert transfer.description is None


def test_nan_quantity_is_rejected():

    data = valid_stock_transfer_data()
    data["quantity"] = float("nan")

    with pytest.raises(ValidationError):
        StockTransferCreate(**data)
