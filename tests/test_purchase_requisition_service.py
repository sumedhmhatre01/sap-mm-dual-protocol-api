import pytest

from app.config import settings
from app.schemas.material import MaterialCreate
from app.schemas.purchase_requisition import (
    PurchaseRequisitionCreate,
    PurchaseRequisitionUpdate,
)
from app.services.material_service import MaterialService
from app.services.purchase_requisition_service import (
    PurchaseRequisitionService,
)
from app.storage import JSONStorageManager


@pytest.fixture
def requisition_environment(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "DATA_DIR", tmp_path)

    storage = JSONStorageManager()

    # Create test plant master data.
    storage.write_json(
        "plants.json",
        [{"plant_code": "PLANT-1000", "plant_name": "Main Plant", "status": "ACTIVE"}],
    )

    # Create test material master data.
    material_service = MaterialService()

    material_service.create_material(
        MaterialCreate(
            material_code="RM-1001",
            material_name="Raw Material A",
            material_type="ROH",
            base_unit="KG",
        )
    )

    requisition_service = PurchaseRequisitionService()

    return storage, material_service, requisition_service


def create_requisition_data(**overrides):
    data = {
        "requested_by": "John",
        "plant_code": "PLANT-1000",
        "required_date": "2026-12-20",
        "description": "Raw material requirement",
        "items": [{"material_code": "RM-1001", "quantity": 100, "unit": "KG"}],
    }

    data.update(overrides)

    return PurchaseRequisitionCreate(**data)


def test_create_purchase_requisition(requisition_environment):
    _, _, service = requisition_environment

    result = service.create_purchase_requisition(create_requisition_data())

    assert result["purchase_requisition_id"] == "PR-000001"
    assert result["requested_by"] == "John"
    assert result["plant_code"] == "PLANT-1000"
    assert result["status"] == "PENDING"
    assert len(result["items"]) == 1
    assert result["items"][0]["material_id"] == "MAT-000001"
    assert result["approved_by"] is None
    assert result["rejected_by"] is None


def test_generate_sequential_requisition_ids(requisition_environment):
    _, _, service = requisition_environment

    first = service.create_purchase_requisition(create_requisition_data())

    second = service.create_purchase_requisition(
        create_requisition_data(requested_by="Peter")
    )

    assert first["purchase_requisition_id"] == "PR-000001"
    assert second["purchase_requisition_id"] == "PR-000002"


def test_reject_non_existing_plant(requisition_environment):
    _, _, service = requisition_environment

    with pytest.raises(ValueError, match="does not exist"):
        service.create_purchase_requisition(
            create_requisition_data(plant_code="PLANT-9999")
        )


def test_reject_inactive_plant(requisition_environment):
    storage, _, service = requisition_environment

    storage.write_json(
        "plants.json",
        [
            {
                "plant_code": "PLANT-1000",
                "plant_name": "Main Plant",
                "status": "INACTIVE",
            }
        ],
    )

    with pytest.raises(ValueError, match="not active"):
        service.create_purchase_requisition(create_requisition_data())


def test_reject_non_existing_material(requisition_environment):
    _, _, service = requisition_environment

    data = {
        "requested_by": "John",
        "plant_code": "PLANT-1000",
        "required_date": "2026-12-20",
        "items": [{"material_code": "RM-9999", "quantity": 100, "unit": "KG"}],
    }

    with pytest.raises(ValueError, match="does not exist"):
        service.create_purchase_requisition(PurchaseRequisitionCreate(**data))


def test_reject_inactive_material(requisition_environment):
    storage, _, service = requisition_environment

    materials = storage.read_json("materials.json", [])
    materials[0]["status"] = "INACTIVE"
    storage.write_json("materials.json", materials)

    with pytest.raises(ValueError, match="is not active"):
        service.create_purchase_requisition(create_requisition_data())


def test_reject_material_unit_mismatch(requisition_environment):
    _, _, service = requisition_environment

    data = {
        "requested_by": "John",
        "plant_code": "PLANT-1000",
        "required_date": "2026-12-20",
        "items": [{"material_code": "RM-1001", "quantity": 100, "unit": "L"}],
    }

    with pytest.raises(ValueError, match="does not match the base unit"):
        service.create_purchase_requisition(PurchaseRequisitionCreate(**data))


def test_approve_purchase_requisition(requisition_environment):
    _, _, service = requisition_environment

    created = service.create_purchase_requisition(create_requisition_data())

    approved = service.approve_purchase_requisition(
        created["purchase_requisition_id"], approved_by="Manager"
    )

    assert approved is not None
    assert approved["status"] == "APPROVED"
    assert approved["approved_by"] == "Manager"
    assert approved["approved_at"] is not None


def test_reject_purchase_requisition(requisition_environment):
    _, _, service = requisition_environment

    created = service.create_purchase_requisition(create_requisition_data())

    rejected = service.reject_purchase_requisition(
        created["purchase_requisition_id"],
        rejected_by="Manager",
        reason="Requirement not approved",
    )

    assert rejected is not None
    assert rejected["status"] == "REJECTED"
    assert rejected["rejected_by"] == "Manager"
    assert rejected["rejected_at"] is not None
    assert rejected["rejection_reason"] == "Requirement not approved"


def test_update_pending_purchase_requisition(requisition_environment):
    _, _, service = requisition_environment

    created = service.create_purchase_requisition(create_requisition_data())

    updated = service.update_purchase_requisition(
        created["purchase_requisition_id"],
        PurchaseRequisitionUpdate(
            requested_by="Peter", description="Updated requirement"
        ),
    )

    assert updated is not None
    assert updated["requested_by"] == "Peter"
    assert updated["description"] == "Updated requirement"
    assert updated["updated_at"] is not None


def test_cannot_update_approved_purchase_requisition(requisition_environment):
    _, _, service = requisition_environment

    created = service.create_purchase_requisition(create_requisition_data())

    service.approve_purchase_requisition(
        created["purchase_requisition_id"], approved_by="Manager"
    )

    with pytest.raises(ValueError, match="Only pending"):
        service.update_purchase_requisition(
            created["purchase_requisition_id"],
            PurchaseRequisitionUpdate(requested_by="Peter"),
        )


def test_cannot_approve_rejected_purchase_requisition(requisition_environment):
    _, _, service = requisition_environment

    created = service.create_purchase_requisition(create_requisition_data())

    service.reject_purchase_requisition(
        created["purchase_requisition_id"], rejected_by="Manager", reason="Not required"
    )

    with pytest.raises(ValueError, match="Only pending"):
        service.approve_purchase_requisition(
            created["purchase_requisition_id"], approved_by="Another Manager"
        )
