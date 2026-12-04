import pytest

from concurrent.futures import ThreadPoolExecutor

from app.config import settings
from app.schemas.material import MaterialCreate
from app.schemas.vendor import VendorCreate
from app.services.material_service import MaterialService
from app.services.vendor_service import VendorService
from app.storage import JSONStorageManager


@pytest.fixture
def test_environment(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "DATA_DIR", tmp_path)

    storage = JSONStorageManager()

    material_service = MaterialService()
    vendor_service = VendorService()

    return storage, material_service, vendor_service


def test_prevent_material_deletion_when_referenced_by_purchase_order(test_environment):
    storage, material_service, _ = test_environment

    material = material_service.create_material(
        MaterialCreate(
            material_code="RM-1001",
            material_name="Raw Material A",
            material_type="ROH",
            base_unit="KG",
        )
    )

    storage.write_json(
        "purchase_orders.json",
        [
            {
                "purchase_order_id": "PO-000001",
                "items": [{"material_id": material["material_id"], "quantity": 100}],
            }
        ],
    )

    with pytest.raises(ValueError, match="PO-000001"):
        material_service.delete_material(material["material_id"])

    assert material_service.get_material_by_id(material["material_id"]) is not None


def test_prevent_material_deletion_when_referenced_by_material_code(test_environment):
    storage, material_service, _ = test_environment

    material = material_service.create_material(
        MaterialCreate(
            material_code="RM-1001",
            material_name="Raw Material A",
            material_type="ROH",
            base_unit="KG",
        )
    )

    storage.write_json(
        "purchase_requisitions.json",
        [
            {
                "purchase_requisition_id": "PR-000001",
                "items": [{"material_code": "RM-1001", "quantity": 50}],
            }
        ],
    )

    with pytest.raises(ValueError, match="PR-000001"):
        material_service.delete_material(material["material_id"])


def test_prevent_vendor_deletion_when_referenced_by_purchase_order(test_environment):
    storage, _, vendor_service = test_environment

    vendor = vendor_service.create_vendor(
        VendorCreate(vendor_code="V1001", vendor_name="ABC Industrial Suppliers")
    )

    storage.write_json(
        "purchase_orders.json",
        [{"purchase_order_id": "PO-000001", "vendor_id": vendor["vendor_id"]}],
    )

    with pytest.raises(ValueError, match="PO-000001"):
        vendor_service.delete_vendor(vendor["vendor_id"])

    assert vendor_service.get_vendor_by_id(vendor["vendor_id"]) is not None


def test_prevent_vendor_deletion_when_referenced_by_vendor_code(test_environment):
    storage, _, vendor_service = test_environment

    vendor = vendor_service.create_vendor(
        VendorCreate(vendor_code="V1001", vendor_name="ABC Industrial Suppliers")
    )

    storage.write_json(
        "purchase_requisitions.json",
        [{"purchase_requisition_id": "PR-000001", "vendor_code": "V1001"}],
    )

    with pytest.raises(ValueError, match="PR-000001"):
        vendor_service.delete_vendor(vendor["vendor_id"])


def test_allow_material_deletion_when_not_referenced(test_environment):
    _, material_service, _ = test_environment

    material = material_service.create_material(
        MaterialCreate(
            material_code="RM-1001",
            material_name="Raw Material A",
            material_type="ROH",
            base_unit="KG",
        )
    )

    deleted = material_service.delete_material(material["material_id"])

    assert deleted is not None
    assert material_service.get_material_by_id(material["material_id"]) is None


def test_allow_vendor_deletion_when_not_referenced(test_environment):
    _, _, vendor_service = test_environment

    vendor = vendor_service.create_vendor(
        VendorCreate(vendor_code="V1001", vendor_name="ABC Industrial Suppliers")
    )

    deleted = vendor_service.delete_vendor(vendor["vendor_id"])

    assert deleted is not None
    assert vendor_service.get_vendor_by_id(vendor["vendor_id"]) is None


def test_concurrent_material_creation_prevents_duplicate_codes(test_environment):
    _, material_service, _ = test_environment

    def create_material():
        try:
            material_service.create_material(
                MaterialCreate(
                    material_code="RM-CONCURRENT",
                    material_name="Concurrent Material",
                    material_type="ROH",
                    base_unit="KG",
                )
            )
            return "created"

        except ValueError:
            return "duplicate"

    with ThreadPoolExecutor(max_workers=10) as executor:
        results = list(executor.map(lambda _: create_material(), range(10)))

    assert results.count("created") == 1
    assert results.count("duplicate") == 9

    materials = material_service.get_all_materials()

    assert len(materials) == 1
    assert materials[0]["material_code"] == "RM-CONCURRENT"


def test_concurrent_vendor_creation_prevents_duplicate_codes(test_environment):
    _, _, vendor_service = test_environment

    def create_vendor():
        try:
            vendor_service.create_vendor(
                VendorCreate(
                    vendor_code="V-CONCURRENT", vendor_name="Concurrent Vendor"
                )
            )
            return "created"

        except ValueError:
            return "duplicate"

    with ThreadPoolExecutor(max_workers=10) as executor:
        results = list(executor.map(lambda _: create_vendor(), range(10)))

    assert results.count("created") == 1
    assert results.count("duplicate") == 9

    vendors = vendor_service.get_all_vendors()

    assert len(vendors) == 1
    assert vendors[0]["vendor_code"] == "V-CONCURRENT"
