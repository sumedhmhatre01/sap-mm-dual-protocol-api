from typing import Any

from app.storage import JSONStorageManager


class MasterDataReferenceService:
    """
    Checks whether materials or vendors are referenced
    by existing SAP MM business documents.
    """

    MATERIAL_REFERENCE_FILES = [
        "purchase_requisitions.json",
        "purchase_orders.json",
        "goods_receipts.json",
        "inventory.json",
        "goods_movements.json",
        "stock_transfers.json",
    ]

    VENDOR_REFERENCE_FILES = [
        "purchase_requisitions.json",
        "purchase_orders.json",
        "goods_receipts.json",
    ]

    MATERIAL_REFERENCE_FIELDS = {
        "material_id",
        "material_code",
    }

    VENDOR_REFERENCE_FIELDS = {
        "vendor_id",
        "vendor_code",
    }

    def __init__(self):
        self.storage = JSONStorageManager()

    def find_material_references(self, material: dict[str, Any]) -> list[str]:
        """
        Find business documents referencing a material.
        """

        reference_values = {
            value
            for value in (
                material.get("material_id"),
                material.get("material_code"),
            )
            if value is not None
        }

        return self._find_references(
            file_names=self.MATERIAL_REFERENCE_FILES,
            reference_fields=self.MATERIAL_REFERENCE_FIELDS,
            reference_values=reference_values,
        )

    def find_vendor_references(self, vendor: dict[str, Any]) -> list[str]:
        """
        Find business documents referencing a vendor.
        """

        reference_values = {
            value
            for value in (
                vendor.get("vendor_id"),
                vendor.get("vendor_code"),
            )
            if value is not None
        }

        return self._find_references(
            file_names=self.VENDOR_REFERENCE_FILES,
            reference_fields=self.VENDOR_REFERENCE_FIELDS,
            reference_values=reference_values,
        )

    def _find_references(
        self,
        file_names: list[str],
        reference_fields: set[str],
        reference_values: set[Any],
    ) -> list[str]:

        references = []

        for file_name in file_names:

            records = self.storage.read_json(file_name, [])

            if not isinstance(records, list):
                raise ValueError(f"{file_name} must contain a JSON array.")

            for index, record in enumerate(records, start=1):

                if self._contains_reference(
                    data=record,
                    reference_fields=reference_fields,
                    reference_values=reference_values,
                ):
                    document_id = self._get_document_id(record)

                    if document_id:
                        reference_label = f"{file_name} ({document_id})"
                    else:
                        reference_label = f"{file_name} (record {index})"

                    references.append(reference_label)

        return references

    def _contains_reference(
        self,
        data: Any,
        reference_fields: set[str],
        reference_values: set[Any],
    ) -> bool:
        """
        Recursively inspect dictionaries and lists for references.
        """

        if isinstance(data, dict):

            for key, value in data.items():

                if key in reference_fields and value in reference_values:
                    return True

                if self._contains_reference(
                    value,
                    reference_fields,
                    reference_values,
                ):
                    return True

        elif isinstance(data, list):

            for item in data:
                if self._contains_reference(
                    item,
                    reference_fields,
                    reference_values,
                ):
                    return True

        return False

    @staticmethod
    def _get_document_id(record: Any) -> str | None:
        """
        Extract a useful document identifier for error messages.
        """

        if not isinstance(record, dict):
            return None

        possible_id_fields = [
            "purchase_requisition_id",
            "purchase_order_id",
            "goods_receipt_id",
            "movement_id",
            "stock_transfer_id",
            "document_id",
            "id",
        ]

        for field in possible_id_fields:
            value = record.get(field)

            if value is not None:
                return str(value)

        return None
