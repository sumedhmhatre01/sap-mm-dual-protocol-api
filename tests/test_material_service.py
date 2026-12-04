import pytest
from pydantic import ValidationError

from app.config import settings
from app.schemas.material import MaterialCreate, MaterialUpdate
from app.services.material_service import MaterialService


@pytest.fixture
def material_service(tmp_path, monkeypatch):
    # Use a temporary directory so tests do not modify project data.
    monkeypatch.setattr(settings, "DATA_DIR", tmp_path)
    return MaterialService()


def test_create_material(material_service):
    material_data = MaterialCreate(
        material_code="RM-1001",
        material_name="Raw Material A",
        material_type="ROH",
        base_unit="KG",
        description="Raw material for production",
    )

    result = material_service.create_material(material_data)

    assert result["material_id"] == "MAT-000001"
    assert result["material_code"] == "RM-1001"
    assert result["material_name"] == "Raw Material A"
    assert result["status"] == "ACTIVE"
    assert result["created_at"] is not None
    assert result["updated_at"] is None


def test_generate_sequential_material_ids(material_service):
    first = material_service.create_material(
        MaterialCreate(
            material_code="RM-1001",
            material_name="Material A",
            material_type="ROH",
            base_unit="KG",
        )
    )

    second = material_service.create_material(
        MaterialCreate(
            material_code="RM-1002",
            material_name="Material B",
            material_type="ROH",
            base_unit="KG",
        )
    )

    assert first["material_id"] == "MAT-000001"
    assert second["material_id"] == "MAT-000002"


def test_prevent_duplicate_material_code(material_service):
    material_data = MaterialCreate(
        material_code="RM-1001",
        material_name="Material A",
        material_type="ROH",
        base_unit="KG",
    )

    material_service.create_material(material_data)

    with pytest.raises(ValueError, match="already exists"):
        material_service.create_material(material_data)


def test_get_all_materials(material_service):
    material_service.create_material(
        MaterialCreate(
            material_code="RM-1001",
            material_name="Material A",
            material_type="ROH",
            base_unit="KG",
        )
    )

    materials = material_service.get_all_materials()

    assert len(materials) == 1
    assert materials[0]["material_code"] == "RM-1001"


def test_get_material_by_id(material_service):
    created = material_service.create_material(
        MaterialCreate(
            material_code="RM-1001",
            material_name="Material A",
            material_type="ROH",
            base_unit="KG",
        )
    )

    result = material_service.get_material_by_id(created["material_id"])

    assert result is not None
    assert result["material_code"] == "RM-1001"


def test_get_material_by_code(material_service):
    material_service.create_material(
        MaterialCreate(
            material_code="RM-1001",
            material_name="Material A",
            material_type="ROH",
            base_unit="KG",
        )
    )

    result = material_service.get_material_by_code("RM-1001")

    assert result is not None
    assert result["material_name"] == "Material A"


def test_update_material(material_service):
    created = material_service.create_material(
        MaterialCreate(
            material_code="RM-1001",
            material_name="Material A",
            material_type="ROH",
            base_unit="KG",
        )
    )

    updates = MaterialUpdate(material_name="Updated Material A")

    result = material_service.update_material(created["material_id"], updates)

    assert result is not None
    assert result["material_name"] == "Updated Material A"
    assert result["updated_at"] is not None


def test_update_material_status(material_service):
    created = material_service.create_material(
        MaterialCreate(
            material_code="RM-1001",
            material_name="Material A",
            material_type="ROH",
            base_unit="KG",
        )
    )

    result = material_service.update_material(
        created["material_id"], MaterialUpdate(status="INACTIVE")
    )

    assert result["status"] == "INACTIVE"


def test_reject_invalid_material_status():
    with pytest.raises(ValidationError):
        MaterialUpdate(status="DELETED")


def test_update_non_existing_material(material_service):
    result = material_service.update_material(
        "MAT-999999", MaterialUpdate(material_name="Unknown")
    )

    assert result is None


def test_delete_material(material_service):
    created = material_service.create_material(
        MaterialCreate(
            material_code="RM-1001",
            material_name="Material A",
            material_type="ROH",
            base_unit="KG",
        )
    )

    deleted = material_service.delete_material(created["material_id"])

    assert deleted is not None
    assert deleted["material_id"] == created["material_id"]

    assert material_service.get_material_by_id(created["material_id"]) is None


def test_delete_non_existing_material(material_service):
    result = material_service.delete_material("MAT-999999")

    assert result is None
