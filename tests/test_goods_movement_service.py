import pytest

from app.config import settings
from app.schemas import GoodsMovementCreate
from app.services.goods_movement_service import GoodsMovementService
from app.storage import JSONStorageManager


@pytest.fixture
def goods_movement_environment(tmp_path, monkeypatch):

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
            }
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
            }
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

    storage.write_json("goods_movements.json", [])
    storage.write_json("counters.json", {})

    service = GoodsMovementService()

    return {"storage": storage, "service": service}


def create_movement_data(**overrides):

    data = {
        "movement_type": "GOODS_ISSUE",
        "movement_date": "2026-12-04",
        "reference_document": "REF-1001",
        "performed_by": "John",
        "description": "Material issued for production",
        "material_code": "RM-1001",
        "plant_code": "PLANT-1000",
        "storage_location_code": "SL-1000",
        "quantity": 30,
        "unit": "KG",
    }

    data.update(overrides)

    return GoodsMovementCreate(**data)


# --------------------------------------------------
# SUCCESSFUL GOODS ISSUE
# --------------------------------------------------


def test_create_goods_movement(goods_movement_environment):

    service = goods_movement_environment["service"]

    result = service.create_goods_movement(create_movement_data())

    assert result["goods_movement_id"] == "GM-000001"
    assert result["movement_type"] == "GOODS_ISSUE"
    assert result["material_code"] == "RM-1001"
    assert result["quantity"] == 30


def test_generate_sequential_movement_ids(goods_movement_environment):

    service = goods_movement_environment["service"]

    first = service.create_goods_movement(create_movement_data())

    second = service.create_goods_movement(create_movement_data(quantity=10))

    assert first["goods_movement_id"] == "GM-000001"
    assert second["goods_movement_id"] == "GM-000002"


# --------------------------------------------------
# MOVEMENT TYPE VALIDATION
# --------------------------------------------------


def test_reject_unsupported_movement_type(goods_movement_environment):

    service = goods_movement_environment["service"]

    data = create_movement_data(movement_type="GOODS_RECEIPT")

    with pytest.raises(ValueError, match="Only GOODS_ISSUE movement type is supported"):
        service.create_goods_movement(data)


# --------------------------------------------------
# MATERIAL VALIDATION
# --------------------------------------------------


def test_reject_missing_material(goods_movement_environment):

    service = goods_movement_environment["service"]

    data = create_movement_data(material_code="RM-9999")

    with pytest.raises(ValueError, match="Material not found"):
        service.create_goods_movement(data)


def test_reject_inactive_material(goods_movement_environment):

    environment = goods_movement_environment

    materials = environment["storage"].read_json("materials.json")

    materials[0]["status"] = "INACTIVE"

    environment["storage"].write_json("materials.json", materials)

    with pytest.raises(ValueError, match="Material is inactive"):
        environment["service"].create_goods_movement(create_movement_data())


def test_reject_material_unit_mismatch(goods_movement_environment):

    service = goods_movement_environment["service"]

    data = create_movement_data(unit="L")

    with pytest.raises(ValueError, match="Unit mismatch"):
        service.create_goods_movement(data)


# --------------------------------------------------
# PLANT VALIDATION
# --------------------------------------------------


def test_reject_missing_plant(goods_movement_environment):

    service = goods_movement_environment["service"]

    data = create_movement_data(plant_code="PLANT-9999")

    with pytest.raises(ValueError, match="Plant not found"):
        service.create_goods_movement(data)


def test_reject_inactive_plant(goods_movement_environment):

    environment = goods_movement_environment

    plants = environment["storage"].read_json("plants.json")

    plants[0]["status"] = "INACTIVE"

    environment["storage"].write_json("plants.json", plants)

    with pytest.raises(ValueError, match="Plant is inactive"):
        environment["service"].create_goods_movement(create_movement_data())


# --------------------------------------------------
# STORAGE LOCATION VALIDATION
# --------------------------------------------------


def test_reject_missing_storage_location(goods_movement_environment):

    service = goods_movement_environment["service"]

    data = create_movement_data(storage_location_code="SL-9999")

    with pytest.raises(ValueError, match="Storage Location not found"):
        service.create_goods_movement(data)


def test_reject_inactive_storage_location(goods_movement_environment):

    environment = goods_movement_environment

    locations = environment["storage"].read_json("storage_locations.json")

    locations[0]["status"] = "INACTIVE"

    environment["storage"].write_json("storage_locations.json", locations)

    with pytest.raises(ValueError, match="Storage Location is inactive"):
        environment["service"].create_goods_movement(create_movement_data())


def test_reject_storage_location_from_another_plant(goods_movement_environment):

    environment = goods_movement_environment

    locations = environment["storage"].read_json("storage_locations.json")

    locations[0]["plant_code"] = "PLANT-2000"

    environment["storage"].write_json("storage_locations.json", locations)

    with pytest.raises(ValueError, match="does not belong to the specified Plant"):
        environment["service"].create_goods_movement(create_movement_data())


# --------------------------------------------------
# INVENTORY VALIDATION
# --------------------------------------------------


def test_reject_missing_inventory_record(goods_movement_environment):

    environment = goods_movement_environment

    environment["storage"].write_json("inventory.json", [])

    with pytest.raises(ValueError, match="Inventory record not found"):
        environment["service"].create_goods_movement(create_movement_data())


def test_reject_inventory_unit_mismatch(goods_movement_environment):

    environment = goods_movement_environment

    inventory = environment["storage"].read_json("inventory.json")

    inventory[0]["unit"] = "L"

    environment["storage"].write_json("inventory.json", inventory)

    with pytest.raises(ValueError, match="Inventory unit mismatch"):
        environment["service"].create_goods_movement(create_movement_data())


def test_reject_insufficient_inventory(goods_movement_environment):

    service = goods_movement_environment["service"]

    data = create_movement_data(quantity=150)

    with pytest.raises(ValueError, match="Insufficient inventory quantity"):
        service.create_goods_movement(data)


# --------------------------------------------------
# INVENTORY UPDATE
# --------------------------------------------------


def test_goods_issue_reduces_inventory(goods_movement_environment):

    environment = goods_movement_environment

    environment["service"].create_goods_movement(create_movement_data(quantity=30))

    inventory = environment["storage"].read_json("inventory.json")

    assert inventory[0]["quantity"] == 70


def test_goods_issue_does_not_create_negative_inventory(goods_movement_environment):

    environment = goods_movement_environment

    with pytest.raises(ValueError):
        environment["service"].create_goods_movement(create_movement_data(quantity=150))

    inventory = environment["storage"].read_json("inventory.json")

    assert inventory[0]["quantity"] == 100


# --------------------------------------------------
# MOVEMENT HISTORY
# --------------------------------------------------


def test_get_all_goods_movements(goods_movement_environment):

    service = goods_movement_environment["service"]

    service.create_goods_movement(create_movement_data())

    movements = service.get_all_goods_movements()

    assert len(movements) == 1
    assert movements[0]["goods_movement_id"] == "GM-000001"


def test_get_goods_movement_by_id(goods_movement_environment):

    service = goods_movement_environment["service"]

    created = service.create_goods_movement(create_movement_data())

    result = service.get_goods_movement_by_id(created["goods_movement_id"])

    assert result["goods_movement_id"] == "GM-000001"
    assert result["quantity"] == 30
