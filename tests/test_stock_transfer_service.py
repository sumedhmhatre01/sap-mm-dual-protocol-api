import pytest

from app.config import settings
from app.schemas import StockTransferCreate
from app.services.stock_transfer_service import StockTransferService
from app.storage import JSONStorageManager


@pytest.fixture
def stock_transfer_environment(tmp_path, monkeypatch):

    monkeypatch.setattr(settings, "DATA_DIR", tmp_path)

    storage = JSONStorageManager()

    storage.write_json(
        "materials.json",
        [
            {
                "material_id": "MAT-000001",
                "material_code": "RM-1001",
                "material_name": "Raw Material",
                "base_unit": "KG",
                "status": "ACTIVE",
            }
        ],
    )

    storage.write_json(
        "plants.json",
        [
            {
                "plant_id": "PLANT-ID-001",
                "plant_code": "PLANT-1000",
                "plant_name": "Main Plant",
                "status": "ACTIVE",
            },
            {
                "plant_id": "PLANT-ID-002",
                "plant_code": "PLANT-2000",
                "plant_name": "Secondary Plant",
                "status": "ACTIVE",
            },
        ],
    )

    storage.write_json(
        "storage_locations.json",
        [
            {
                "storage_location_id": "SL-ID-001",
                "storage_location_code": "SL-1000",
                "storage_location_name": "Main Store",
                "plant_code": "PLANT-1000",
                "status": "ACTIVE",
            },
            {
                "storage_location_id": "SL-ID-002",
                "storage_location_code": "SL-2000",
                "storage_location_name": "Secondary Store",
                "plant_code": "PLANT-2000",
                "status": "ACTIVE",
            },
            {
                "storage_location_id": "SL-ID-003",
                "storage_location_code": "SL-1001",
                "storage_location_name": "Another Main Store",
                "plant_code": "PLANT-1000",
                "status": "ACTIVE",
            },
        ],
    )

    storage.write_json(
        "inventory.json",
        [
            {
                "inventory_id": "INV-000001",
                "material_id": "MAT-000001",
                "material_code": "RM-1001",
                "material_name": "Raw Material",
                "plant_code": "PLANT-1000",
                "storage_location_code": "SL-1000",
                "quantity": 100,
                "unit": "KG",
                "updated_at": None,
            }
        ],
    )

    storage.write_json("stock_transfers.json", [])
    storage.write_json("counters.json", {})

    service = StockTransferService()

    return {"storage": storage, "service": service}


def create_transfer_data(**overrides):

    data = {
        "transfer_date": "2026-12-04",
        "material_code": "RM-1001",
        "source_plant_code": "PLANT-1000",
        "source_storage_location_code": "SL-1000",
        "destination_plant_code": "PLANT-2000",
        "destination_storage_location_code": "SL-2000",
        "quantity": 30,
        "unit": "KG",
        "transferred_by": "John",
        "reference_document": "TR-1001",
        "description": "Plant-to-plant stock transfer",
    }

    data.update(overrides)

    return StockTransferCreate(**data)


# --------------------------------------------------
# SUCCESSFUL STOCK TRANSFER
# --------------------------------------------------


def test_create_stock_transfer(stock_transfer_environment):

    service = stock_transfer_environment["service"]

    result = service.create_stock_transfer(create_transfer_data())

    assert result["stock_transfer_id"] == "ST-000001"
    assert result["material_code"] == "RM-1001"
    assert result["quantity"] == 30


def test_generate_sequential_transfer_ids(stock_transfer_environment):

    service = stock_transfer_environment["service"]

    first = service.create_stock_transfer(create_transfer_data())

    second = service.create_stock_transfer(
        create_transfer_data(
            destination_plant_code="PLANT-1000",
            destination_storage_location_code="SL-1001",
        )
    )

    assert first["stock_transfer_id"] == "ST-000001"
    assert second["stock_transfer_id"] == "ST-000002"


# --------------------------------------------------
# SOURCE AND DESTINATION VALIDATION
# --------------------------------------------------


def test_reject_same_source_and_destination(stock_transfer_environment):

    service = stock_transfer_environment["service"]

    data = create_transfer_data(
        destination_plant_code="PLANT-1000", destination_storage_location_code="SL-1000"
    )

    with pytest.raises(ValueError, match="Source and destination cannot be the same"):
        service.create_stock_transfer(data)


def test_reject_missing_source_plant(stock_transfer_environment):

    service = stock_transfer_environment["service"]

    data = create_transfer_data(source_plant_code="PLANT-9999")

    with pytest.raises(ValueError, match="Source Plant not found"):
        service.create_stock_transfer(data)


def test_reject_missing_destination_plant(stock_transfer_environment):

    service = stock_transfer_environment["service"]

    data = create_transfer_data(destination_plant_code="PLANT-9999")

    with pytest.raises(ValueError, match="Destination Plant not found"):
        service.create_stock_transfer(data)


def test_reject_inactive_source_plant(stock_transfer_environment):

    environment = stock_transfer_environment

    plants = environment["storage"].read_json("plants.json")
    plants[0]["status"] = "INACTIVE"

    environment["storage"].write_json("plants.json", plants)

    with pytest.raises(ValueError, match="Source Plant is inactive"):
        environment["service"].create_stock_transfer(create_transfer_data())


def test_reject_inactive_destination_plant(stock_transfer_environment):

    environment = stock_transfer_environment

    plants = environment["storage"].read_json("plants.json")
    plants[1]["status"] = "INACTIVE"

    environment["storage"].write_json("plants.json", plants)

    with pytest.raises(ValueError, match="Destination Plant is inactive"):
        environment["service"].create_stock_transfer(create_transfer_data())


# --------------------------------------------------
# MATERIAL VALIDATION
# --------------------------------------------------


def test_reject_missing_material(stock_transfer_environment):

    service = stock_transfer_environment["service"]

    data = create_transfer_data(material_code="RM-9999")

    with pytest.raises(ValueError, match="Material not found"):
        service.create_stock_transfer(data)


def test_reject_inactive_material(stock_transfer_environment):

    environment = stock_transfer_environment

    materials = environment["storage"].read_json("materials.json")
    materials[0]["status"] = "INACTIVE"

    environment["storage"].write_json("materials.json", materials)

    with pytest.raises(ValueError, match="Material is inactive"):
        environment["service"].create_stock_transfer(create_transfer_data())


def test_reject_material_unit_mismatch(stock_transfer_environment):

    service = stock_transfer_environment["service"]

    data = create_transfer_data(unit="L")

    with pytest.raises(ValueError, match="Unit mismatch"):
        service.create_stock_transfer(data)


# --------------------------------------------------
# STORAGE LOCATION VALIDATION
# --------------------------------------------------


def test_reject_missing_source_storage_location(stock_transfer_environment):

    service = stock_transfer_environment["service"]

    data = create_transfer_data(source_storage_location_code="SL-9999")

    with pytest.raises(ValueError, match="Source Storage Location not found"):
        service.create_stock_transfer(data)


def test_reject_missing_destination_storage_location(stock_transfer_environment):

    service = stock_transfer_environment["service"]

    data = create_transfer_data(destination_storage_location_code="SL-9999")

    with pytest.raises(ValueError, match="Destination Storage Location not found"):
        service.create_stock_transfer(data)


def test_reject_inactive_source_storage_location(stock_transfer_environment):

    environment = stock_transfer_environment

    locations = environment["storage"].read_json("storage_locations.json")

    locations[0]["status"] = "INACTIVE"

    environment["storage"].write_json("storage_locations.json", locations)

    with pytest.raises(ValueError, match="Source Storage Location is inactive"):
        environment["service"].create_stock_transfer(create_transfer_data())


def test_reject_inactive_destination_storage_location(stock_transfer_environment):

    environment = stock_transfer_environment

    locations = environment["storage"].read_json("storage_locations.json")

    locations[1]["status"] = "INACTIVE"

    environment["storage"].write_json("storage_locations.json", locations)

    with pytest.raises(ValueError, match="Destination Storage Location is inactive"):
        environment["service"].create_stock_transfer(create_transfer_data())


def test_reject_source_location_from_another_plant(stock_transfer_environment):

    environment = stock_transfer_environment

    locations = environment["storage"].read_json("storage_locations.json")

    locations[0]["plant_code"] = "PLANT-2000"

    environment["storage"].write_json("storage_locations.json", locations)

    with pytest.raises(ValueError, match="Source Storage Location does not belong"):
        environment["service"].create_stock_transfer(create_transfer_data())


def test_reject_destination_location_from_another_plant(stock_transfer_environment):

    environment = stock_transfer_environment

    locations = environment["storage"].read_json("storage_locations.json")

    locations[1]["plant_code"] = "PLANT-1000"

    environment["storage"].write_json("storage_locations.json", locations)

    with pytest.raises(
        ValueError, match="Destination Storage Location does not belong"
    ):
        environment["service"].create_stock_transfer(create_transfer_data())


# --------------------------------------------------
# INVENTORY VALIDATION
# --------------------------------------------------


def test_reject_missing_source_inventory(stock_transfer_environment):

    environment = stock_transfer_environment

    environment["storage"].write_json("inventory.json", [])

    with pytest.raises(ValueError, match="Source inventory record not found"):
        environment["service"].create_stock_transfer(create_transfer_data())


def test_reject_source_inventory_unit_mismatch(stock_transfer_environment):

    environment = stock_transfer_environment

    inventory = environment["storage"].read_json("inventory.json")
    inventory[0]["unit"] = "L"

    environment["storage"].write_json("inventory.json", inventory)

    with pytest.raises(ValueError, match="Source inventory unit mismatch"):
        environment["service"].create_stock_transfer(create_transfer_data())


def test_reject_insufficient_source_inventory(stock_transfer_environment):

    service = stock_transfer_environment["service"]

    data = create_transfer_data(quantity=150)

    with pytest.raises(ValueError, match="Insufficient source inventory quantity"):
        service.create_stock_transfer(data)


def test_reject_destination_inventory_unit_mismatch(stock_transfer_environment):

    environment = stock_transfer_environment

    inventory = environment["storage"].read_json("inventory.json")

    inventory.append(
        {
            "inventory_id": "INV-000002",
            "material_id": "MAT-000001",
            "material_code": "RM-1001",
            "material_name": "Raw Material",
            "plant_code": "PLANT-2000",
            "storage_location_code": "SL-2000",
            "quantity": 10,
            "unit": "L",
            "updated_at": None,
        }
    )

    environment["storage"].write_json("inventory.json", inventory)

    with pytest.raises(ValueError, match="Destination inventory unit mismatch"):
        environment["service"].create_stock_transfer(create_transfer_data())


# --------------------------------------------------
# INVENTORY UPDATE
# --------------------------------------------------


def test_stock_transfer_reduces_source_inventory(stock_transfer_environment):

    environment = stock_transfer_environment

    environment["service"].create_stock_transfer(create_transfer_data())

    inventory = environment["storage"].read_json("inventory.json")

    source = next(
        item
        for item in inventory
        if item["plant_code"] == "PLANT-1000"
        and item["storage_location_code"] == "SL-1000"
    )

    assert source["quantity"] == 70


def test_stock_transfer_creates_destination_inventory(stock_transfer_environment):

    environment = stock_transfer_environment

    environment["service"].create_stock_transfer(create_transfer_data())

    inventory = environment["storage"].read_json("inventory.json")

    destination = next(
        item
        for item in inventory
        if item["plant_code"] == "PLANT-2000"
        and item["storage_location_code"] == "SL-2000"
    )

    assert destination["quantity"] == 30
    assert destination["storage_location_code"] == "SL-2000"


def test_stock_transfer_updates_existing_destination_inventory(
    stock_transfer_environment,
):

    environment = stock_transfer_environment

    inventory = environment["storage"].read_json("inventory.json")

    inventory.append(
        {
            "inventory_id": "INV-000002",
            "material_id": "MAT-000001",
            "material_code": "RM-1001",
            "material_name": "Raw Material",
            "plant_code": "PLANT-2000",
            "storage_location_code": "SL-2000",
            "quantity": 20,
            "unit": "KG",
            "updated_at": None,
        }
    )

    environment["storage"].write_json("inventory.json", inventory)

    environment["service"].create_stock_transfer(create_transfer_data())

    updated_inventory = environment["storage"].read_json("inventory.json")

    destination = next(
        item
        for item in updated_inventory
        if item["plant_code"] == "PLANT-2000"
        and item["storage_location_code"] == "SL-2000"
    )

    assert destination["quantity"] == 50


def test_storage_location_to_storage_location_transfer(stock_transfer_environment):

    environment = stock_transfer_environment

    data = create_transfer_data(
        destination_plant_code="PLANT-1000", destination_storage_location_code="SL-1001"
    )

    environment["service"].create_stock_transfer(data)

    inventory = environment["storage"].read_json("inventory.json")

    destination = next(
        item for item in inventory if item["storage_location_code"] == "SL-1001"
    )

    assert destination["quantity"] == 30


# --------------------------------------------------
# TRANSFER HISTORY
# --------------------------------------------------


def test_get_all_stock_transfers(stock_transfer_environment):

    service = stock_transfer_environment["service"]

    service.create_stock_transfer(create_transfer_data())

    transfers = service.get_all_stock_transfers()

    assert len(transfers) == 1
    assert transfers[0]["stock_transfer_id"] == "ST-000001"


def test_get_stock_transfer_by_id(stock_transfer_environment):

    service = stock_transfer_environment["service"]

    created = service.create_stock_transfer(create_transfer_data())

    result = service.get_stock_transfer_by_id(created["stock_transfer_id"])

    assert result["stock_transfer_id"] == "ST-000001"
    assert result["quantity"] == 30
