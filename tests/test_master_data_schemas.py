import pytest
from pydantic import ValidationError

from app.schemas.material import MaterialCreate, MaterialUpdate
from app.schemas.vendor import VendorCreate, VendorUpdate


def test_material_code_required():
    with pytest.raises(ValidationError):
        MaterialCreate(material_name="Material A", material_type="ROH", base_unit="KG")


def test_material_update_rejects_material_code():
    with pytest.raises(ValidationError):
        MaterialUpdate(material_code="RM-2001")


def test_material_update_rejects_invalid_status():
    with pytest.raises(ValidationError):
        MaterialUpdate(status="DELETED")


def test_vendor_update_rejects_vendor_code():
    with pytest.raises(ValidationError):
        VendorUpdate(vendor_code="V2001")


def test_vendor_update_rejects_invalid_status():
    with pytest.raises(ValidationError):
        VendorUpdate(status="DELETED")


def test_vendor_rejects_invalid_email():
    with pytest.raises(ValidationError):
        VendorCreate(vendor_code="V2001", vendor_name="Vendor A", email="not-an-email")


def test_vendor_accepts_valid_email():
    vendor = VendorCreate(
        vendor_code="V2001", vendor_name="Vendor A", email="contact@example.com"
    )

    assert vendor.email == "contact@example.com"


def test_update_rejects_unexpected_fields():
    with pytest.raises(ValidationError):
        MaterialUpdate(unknown_field="value")

    with pytest.raises(ValidationError):
        VendorUpdate(unknown_field="value")
