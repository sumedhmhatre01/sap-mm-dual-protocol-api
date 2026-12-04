from datetime import datetime, timezone
from typing import Any

from app.repositories import JSONRepository
from app.schemas.vendor import VendorCreate, VendorUpdate
from app.services.master_data_reference_service import (
    MasterDataReferenceService,
)
from app.storage import JSONStorageManager


class VendorService:

    def __init__(self):
        self.repository = JSONRepository(file_name="vendors.json", id_field="vendor_id")
        self.storage = JSONStorageManager()
        self.reference_service = MasterDataReferenceService()

    def create_vendor(self, vendor_data: VendorCreate) -> dict[str, Any]:
        """
        Create a vendor while preventing duplicate vendor codes.
        """

        with self.storage.file_lock("vendors.json"):

            existing_vendors = self.repository.get_all()

            for vendor in existing_vendors:
                if vendor.get("vendor_code") == vendor_data.vendor_code:
                    raise ValueError(
                        f"Vendor code '{vendor_data.vendor_code}' already exists."
                    )

            vendor_id = self._generate_vendor_id()

            vendor = {
                "vendor_id": vendor_id,
                **vendor_data.model_dump(),
                "status": "ACTIVE",
                "created_at": self._current_timestamp(),
                "updated_at": None,
            }

            return self.repository.create(vendor)

    def get_all_vendors(self) -> list[dict[str, Any]]:
        return self.repository.get_all()

    def get_vendor_by_id(self, vendor_id: str) -> dict[str, Any] | None:

        return self.repository.get_by_id(vendor_id)

    def get_vendor_by_code(self, vendor_code: str) -> dict[str, Any] | None:

        vendors = self.repository.get_all()

        for vendor in vendors:
            if vendor.get("vendor_code") == vendor_code:
                return vendor

        return None

    def update_vendor(
        self, vendor_id: str, update_data: VendorUpdate
    ) -> dict[str, Any] | None:

        with self.storage.file_lock("vendors.json"):

            existing = self.repository.get_by_id(vendor_id)

            if existing is None:
                return None

            updates = update_data.model_dump(exclude_unset=True)

            if not updates:
                raise ValueError("No update fields were supplied.")

            updates["updated_at"] = self._current_timestamp()

            return self.repository.update(vendor_id, updates)

    def delete_vendor(self, vendor_id: str) -> dict[str, Any] | None:
        """
        Delete a vendor only when no business documents reference it.
        """

        with self.storage.file_lock("vendors.json"):

            vendor = self.repository.get_by_id(vendor_id)

            if vendor is None:
                return None

            references = self.reference_service.find_vendor_references(vendor)

            if references:
                reference_details = ", ".join(references)

                raise ValueError(
                    f"Cannot delete vendor '{vendor_id}'. "
                    f"It is referenced by: {reference_details}"
                )

            return self.repository.delete(vendor_id)

    def _generate_vendor_id(self) -> str:
        """
        Generate sequential vendor IDs using counters.json.
        """

        with self.storage.file_lock("counters.json"):

            counters = self.storage.read_json("counters.json", {})

            if not isinstance(counters, dict):
                raise ValueError("counters.json must contain a JSON object.")

            next_number = counters.get("vendor", 0) + 1

            counters["vendor"] = next_number

            self.storage.write_json("counters.json", counters)

        return f"VEN-{next_number:06d}"

    @staticmethod
    def _current_timestamp() -> str:
        return datetime.now(timezone.utc).isoformat()
