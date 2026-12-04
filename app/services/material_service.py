from datetime import datetime, timezone
from typing import Any

from app.repositories import JSONRepository
from app.schemas.material import MaterialCreate, MaterialUpdate
from app.services.master_data_reference_service import (
    MasterDataReferenceService,
)
from app.storage import JSONStorageManager


class MaterialService:

    def __init__(self):
        self.repository = JSONRepository(
            file_name="materials.json", id_field="material_id"
        )
        self.storage = JSONStorageManager()
        self.reference_service = MasterDataReferenceService()

    def create_material(self, material_data: MaterialCreate) -> dict[str, Any]:
        """
        Create a material while preventing duplicate material codes.
        """

        with self.storage.file_lock("materials.json"):

            existing = self.repository.search(
                {"material_code": material_data.material_code}
            )

            if existing:
                raise ValueError(
                    f"Material code '{material_data.material_code}' already exists."
                )

            material_id = self._generate_material_id()

            material = {
                "material_id": material_id,
                **material_data.model_dump(),
                "status": "ACTIVE",
                "created_at": self._current_timestamp(),
                "updated_at": None,
            }

            return self.repository.create(material)

    def get_all_materials(self) -> list[dict[str, Any]]:
        return self.repository.get_all()

    def get_material_by_id(self, material_id: str) -> dict[str, Any] | None:
        return self.repository.get_by_id(material_id)

    def get_material_by_code(self, material_code: str) -> dict[str, Any] | None:

        results = self.repository.search({"material_code": material_code})

        return results[0] if results else None

    def update_material(
        self, material_id: str, update_data: MaterialUpdate
    ) -> dict[str, Any] | None:

        with self.storage.file_lock("materials.json"):

            existing = self.repository.get_by_id(material_id)

            if existing is None:
                return None

            updates = update_data.model_dump(exclude_unset=True)

            if not updates:
                raise ValueError("No update fields were supplied.")

            updates["updated_at"] = self._current_timestamp()

            return self.repository.update(material_id, updates)

    def delete_material(self, material_id: str) -> dict[str, Any] | None:
        """
        Delete a material only when no business documents reference it.
        """

        with self.storage.file_lock("materials.json"):

            material = self.repository.get_by_id(material_id)

            if material is None:
                return None

            references = self.reference_service.find_material_references(material)

            if references:
                reference_details = ", ".join(references)

                raise ValueError(
                    f"Cannot delete material '{material_id}'. "
                    f"It is referenced by: {reference_details}"
                )

            return self.repository.delete(material_id)

    def _generate_material_id(self) -> str:
        """
        Generate sequential material IDs using counters.json.
        """

        with self.storage.file_lock("counters.json"):

            counters = self.storage.read_json("counters.json", {})

            if not isinstance(counters, dict):
                raise ValueError("counters.json must contain a JSON object.")

            next_number = counters.get("material", 0) + 1

            counters["material"] = next_number

            self.storage.write_json("counters.json", counters)

        return f"MAT-{next_number:06d}"

    @staticmethod
    def _current_timestamp() -> str:
        return datetime.now(timezone.utc).isoformat()
