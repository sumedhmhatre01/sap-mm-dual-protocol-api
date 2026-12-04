import json

from app.config import settings

BUSINESS_DATA_FILES = [
    "materials.json",
    "vendors.json",
    "plants.json",
    "storage_locations.json",
    "purchase_requisitions.json",
    "purchase_orders.json",
    "goods_receipts.json",
    "inventory.json",
    "goods_movements.json",
    "stock_transfers.json",
]


def test_all_business_data_files_exist():
    for file_name in BUSINESS_DATA_FILES:
        file_path = settings.DATA_DIR / file_name

        assert file_path.exists(), f"{file_name} does not exist."


def test_business_data_files_contain_valid_json_arrays():
    for file_name in BUSINESS_DATA_FILES:
        file_path = settings.DATA_DIR / file_name

        with file_path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        assert isinstance(data, list), f"{file_name} must contain a JSON array."


def test_counters_file_exists_and_contains_json_object():
    file_path = settings.DATA_DIR / "counters.json"

    assert file_path.exists(), "counters.json does not exist."

    with file_path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    assert isinstance(data, dict), "counters.json must contain a JSON object."
