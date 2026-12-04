import pytest
from pydantic import ValidationError

from app.config import settings
from app.schemas.vendor import VendorCreate, VendorUpdate
from app.services.vendor_service import VendorService


@pytest.fixture
def vendor_service(tmp_path, monkeypatch):
    # Use a temporary directory so tests do not modify project data.
    monkeypatch.setattr(settings, "DATA_DIR", tmp_path)
    return VendorService()


def test_create_vendor(vendor_service):
    vendor_data = VendorCreate(
        vendor_code="V1001",
        vendor_name="ABC Industrial Suppliers",
        email="contact@example.com",
        phone="9876543210",
        address="Mumbai, Maharashtra",
        country="India",
    )

    result = vendor_service.create_vendor(vendor_data)

    assert result["vendor_id"] == "VEN-000001"
    assert result["vendor_code"] == "V1001"
    assert result["vendor_name"] == "ABC Industrial Suppliers"
    assert result["status"] == "ACTIVE"
    assert result["created_at"] is not None
    assert result["updated_at"] is None


def test_generate_sequential_vendor_ids(vendor_service):
    first = vendor_service.create_vendor(
        VendorCreate(vendor_code="V1001", vendor_name="Vendor A")
    )

    second = vendor_service.create_vendor(
        VendorCreate(vendor_code="V1002", vendor_name="Vendor B")
    )

    assert first["vendor_id"] == "VEN-000001"
    assert second["vendor_id"] == "VEN-000002"


def test_prevent_duplicate_vendor_code(vendor_service):
    vendor_data = VendorCreate(vendor_code="V1001", vendor_name="Vendor A")

    vendor_service.create_vendor(vendor_data)

    with pytest.raises(ValueError, match="already exists"):
        vendor_service.create_vendor(vendor_data)


def test_get_all_vendors(vendor_service):
    vendor_service.create_vendor(
        VendorCreate(vendor_code="V1001", vendor_name="Vendor A")
    )

    vendors = vendor_service.get_all_vendors()

    assert len(vendors) == 1
    assert vendors[0]["vendor_code"] == "V1001"


def test_get_vendor_by_id(vendor_service):
    created = vendor_service.create_vendor(
        VendorCreate(vendor_code="V1001", vendor_name="Vendor A")
    )

    result = vendor_service.get_vendor_by_id(created["vendor_id"])

    assert result is not None
    assert result["vendor_code"] == "V1001"


def test_get_vendor_by_code(vendor_service):
    vendor_service.create_vendor(
        VendorCreate(vendor_code="V1001", vendor_name="Vendor A")
    )

    result = vendor_service.get_vendor_by_code("V1001")

    assert result is not None
    assert result["vendor_name"] == "Vendor A"


def test_update_vendor(vendor_service):
    created = vendor_service.create_vendor(
        VendorCreate(vendor_code="V1001", vendor_name="Vendor A")
    )

    result = vendor_service.update_vendor(
        created["vendor_id"], VendorUpdate(vendor_name="Updated Vendor A")
    )

    assert result is not None
    assert result["vendor_name"] == "Updated Vendor A"
    assert result["updated_at"] is not None


def test_update_vendor_status(vendor_service):
    created = vendor_service.create_vendor(
        VendorCreate(vendor_code="V1001", vendor_name="Vendor A")
    )

    result = vendor_service.update_vendor(
        created["vendor_id"], VendorUpdate(status="INACTIVE")
    )

    assert result["status"] == "INACTIVE"


def test_reject_invalid_vendor_status():
    with pytest.raises(ValidationError):
        VendorUpdate(status="DELETED")


def test_update_non_existing_vendor(vendor_service):
    result = vendor_service.update_vendor(
        "VEN-999999", VendorUpdate(vendor_name="Unknown Vendor")
    )

    assert result is None


def test_delete_vendor(vendor_service):
    created = vendor_service.create_vendor(
        VendorCreate(vendor_code="V1001", vendor_name="Vendor A")
    )

    deleted = vendor_service.delete_vendor(created["vendor_id"])

    assert deleted is not None
    assert deleted["vendor_id"] == created["vendor_id"]

    assert vendor_service.get_vendor_by_id(created["vendor_id"]) is None


def test_delete_non_existing_vendor(vendor_service):
    result = vendor_service.delete_vendor("VEN-999999")

    assert result is None
