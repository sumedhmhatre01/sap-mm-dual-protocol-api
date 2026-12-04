from datetime import datetime, timezone
from typing import Any

from app.repositories import JSONRepository
from app.schemas.purchase_requisition import (
    PurchaseRequisitionCreate,
    PurchaseRequisitionUpdate,
)
from app.storage import JSONStorageManager


class PurchaseRequisitionService:

    def __init__(self):
        self.repository = JSONRepository(
            file_name="purchase_requisitions.json", id_field="purchase_requisition_id"
        )

        self.material_repository = JSONRepository(
            file_name="materials.json", id_field="material_id"
        )

        self.storage = JSONStorageManager()

    def create_purchase_requisition(
        self, requisition_data: PurchaseRequisitionCreate
    ) -> dict[str, Any]:
        """
        Create a purchase requisition after validating
        its plant and material details.
        """

        with self.storage.file_lock("purchase_requisitions.json"):

            self._validate_plant(requisition_data.plant_code)

            validated_items = self._validate_items(requisition_data.items)

            requisition_id = self._generate_requisition_id()

            requisition = {
                "purchase_requisition_id": requisition_id,
                "requisition_type": requisition_data.requisition_type,
                "requested_by": requisition_data.requested_by,
                "plant_code": requisition_data.plant_code,
                "required_date": requisition_data.required_date.isoformat(),
                "description": requisition_data.description,
                "items": validated_items,
                "status": "PENDING",
                "created_at": self._current_timestamp(),
                "updated_at": None,
                "approved_by": None,
                "approved_at": None,
                "rejected_by": None,
                "rejected_at": None,
                "rejection_reason": None,
            }

            return self.repository.create(requisition)

    def get_all_purchase_requisitions(self) -> list[dict[str, Any]]:
        return self.repository.get_all()

    def get_purchase_requisition_by_id(
        self, requisition_id: str
    ) -> dict[str, Any] | None:

        return self.repository.get_by_id(requisition_id)

    def update_purchase_requisition(
        self, requisition_id: str, update_data: PurchaseRequisitionUpdate
    ) -> dict[str, Any] | None:
        """
        Update a pending purchase requisition.
        """

        with self.storage.file_lock("purchase_requisitions.json"):

            existing = self.repository.get_by_id(requisition_id)

            if existing is None:
                return None

            if existing["status"] != "PENDING":
                raise ValueError("Only pending purchase requisitions can be updated.")

            updates = update_data.model_dump(exclude_unset=True, mode="json")

            if not updates:
                raise ValueError("No update fields were supplied.")

            if "items" in updates:
                validated_items = self._validate_items(update_data.items)
                updates["items"] = validated_items

            updates["updated_at"] = self._current_timestamp()

            return self.repository.update(requisition_id, updates)

    def approve_purchase_requisition(
        self, requisition_id: str, approved_by: str
    ) -> dict[str, Any] | None:
        """
        Approve a pending purchase requisition.
        """

        if not approved_by or not approved_by.strip():
            raise ValueError("Approver name is required.")

        with self.storage.file_lock("purchase_requisitions.json"):

            existing = self.repository.get_by_id(requisition_id)

            if existing is None:
                return None

            if existing["status"] != "PENDING":
                raise ValueError("Only pending purchase requisitions can be approved.")

            updates = {
                "status": "APPROVED",
                "approved_by": approved_by.strip(),
                "approved_at": self._current_timestamp(),
                "updated_at": self._current_timestamp(),
            }

            return self.repository.update(requisition_id, updates)

    def reject_purchase_requisition(
        self, requisition_id: str, rejected_by: str, reason: str
    ) -> dict[str, Any] | None:
        """
        Reject a pending purchase requisition.
        """

        if not rejected_by or not rejected_by.strip():
            raise ValueError("Rejecting user name is required.")

        if not reason or not reason.strip():
            raise ValueError("Rejection reason is required.")

        with self.storage.file_lock("purchase_requisitions.json"):

            existing = self.repository.get_by_id(requisition_id)

            if existing is None:
                return None

            if existing["status"] != "PENDING":
                raise ValueError("Only pending purchase requisitions can be rejected.")

            updates = {
                "status": "REJECTED",
                "rejected_by": rejected_by.strip(),
                "rejected_at": self._current_timestamp(),
                "rejection_reason": reason.strip(),
                "updated_at": self._current_timestamp(),
            }

            return self.repository.update(requisition_id, updates)

    def _validate_plant(self, plant_code: str) -> dict[str, Any]:
        """
        Verify that the requested plant exists and is active.
        """

        plants = self.storage.read_json("plants.json", [])

        if not isinstance(plants, list):
            raise ValueError("plants.json must contain a JSON array.")

        for plant in plants:

            if plant.get("plant_code") == plant_code:

                if plant.get("status") != "ACTIVE":
                    raise ValueError(f"Plant '{plant_code}' is not active.")

                return plant

        raise ValueError(f"Plant '{plant_code}' does not exist.")

    def _validate_items(self, items) -> list[dict[str, Any]]:
        """
        Validate material codes, status and units for PR items.
        """

        validated_items = []

        for item in items:

            material = self.material_repository.search(
                {"material_code": item.material_code}
            )

            if not material:
                raise ValueError(f"Material '{item.material_code}' does not exist.")

            material_record = material[0]

            if material_record.get("status") != "ACTIVE":
                raise ValueError(f"Material '{item.material_code}' is not active.")

            if material_record.get("base_unit") != item.unit:
                raise ValueError(
                    f"Unit '{item.unit}' does not match the base unit "
                    f"'{material_record.get('base_unit')}' of material "
                    f"'{item.material_code}'."
                )

            validated_items.append(
                {
                    "material_id": material_record["material_id"],
                    "material_code": material_record["material_code"],
                    "material_name": material_record["material_name"],
                    "quantity": item.quantity,
                    "unit": item.unit,
                    "storage_location_code": item.storage_location_code,
                    "item_text": item.item_text,
                }
            )

        return validated_items

    def _generate_requisition_id(self) -> str:
        """
        Generate sequential PR numbers using counters.json.
        """

        with self.storage.file_lock("counters.json"):

            counters = self.storage.read_json("counters.json", {})

            if not isinstance(counters, dict):
                raise ValueError("counters.json must contain a JSON object.")

            next_number = counters.get("purchase_requisition", 0) + 1

            counters["purchase_requisition"] = next_number

            self.storage.write_json("counters.json", counters)

        return f"PR-{next_number:06d}"

    @staticmethod
    def _current_timestamp() -> str:
        return datetime.now(timezone.utc).isoformat()
