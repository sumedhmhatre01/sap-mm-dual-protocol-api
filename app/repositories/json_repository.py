from copy import deepcopy
from typing import Any

from app.storage import JSONStorageManager


class JSONRepository:
    """
    Generic repository for managing JSON records.

    Supports:
    - Retrieve all records
    - Retrieve record by ID
    - Create records
    - Update records
    - Delete records
    - Search records
    """

    def __init__(
        self, file_name: str, id_field: str, storage: JSONStorageManager | None = None
    ):

        self.file_name = file_name
        self.id_field = id_field

        self.storage = storage or JSONStorageManager()

        # Initialize the JSON file if missing
        self.storage.initialize_file(self.file_name, [])

    def get_all(self) -> list[dict[str, Any]]:
        """
        Retrieve all records.
        """

        return self.storage.read_json(self.file_name, [])

    def get_by_id(self, record_id: Any) -> dict[str, Any] | None:
        """
        Retrieve a record using its ID.
        """

        records = self.get_all()

        for record in records:

            if record.get(self.id_field) == record_id:
                return record

        return None

    def create(self, record: dict[str, Any]) -> dict[str, Any]:
        """
        Insert a new record.

        Duplicate IDs are not permitted.
        """

        if not isinstance(record, dict):
            raise ValueError("Record must be a dictionary.")

        record_id = record.get(self.id_field)

        if record_id is None:
            raise ValueError(f"Missing required field: {self.id_field}")

        new_record = deepcopy(record)

        with self.storage.file_lock(self.file_name):

            records = self.storage.read_json(self.file_name, [])

            for existing in records:

                if existing.get(self.id_field) == record_id:
                    raise ValueError(
                        f"Record with {self.id_field} " f"'{record_id}' already exists."
                    )

            records.append(new_record)

            self.storage.write_json(self.file_name, records)

        return deepcopy(new_record)

    def update(self, record_id: Any, updates: dict[str, Any]) -> dict[str, Any] | None:
        """
        Update an existing record.

        The record ID cannot be changed.
        """

        if not isinstance(updates, dict):
            raise ValueError("Updates must be a dictionary.")

        if self.id_field in updates and updates[self.id_field] != record_id:
            raise ValueError("Record ID cannot be changed.")

        with self.storage.file_lock(self.file_name):

            records = self.storage.read_json(self.file_name, [])

            for record in records:

                if record.get(self.id_field) == record_id:

                    record.update(deepcopy(updates))

                    self.storage.write_json(self.file_name, records)

                    return deepcopy(record)

        return None

    def delete(self, record_id: Any) -> dict[str, Any] | None:
        """
        Delete a record using its ID.

        Returns the deleted record.
        """

        with self.storage.file_lock(self.file_name):

            records = self.storage.read_json(self.file_name, [])

            for index, record in enumerate(records):

                if record.get(self.id_field) == record_id:

                    deleted_record = records.pop(index)

                    self.storage.write_json(self.file_name, records)

                    return deepcopy(deleted_record)

        return None

    def search(self, criteria: dict[str, Any]) -> list[dict[str, Any]]:
        """
        Search records using multiple fields.

        String values use case-insensitive
        partial matching.

        Non-string values use exact matching.
        """

        if not isinstance(criteria, dict):
            raise ValueError("Search criteria must be a dictionary.")

        records = self.get_all()

        results = []

        for record in records:

            matches = True

            for field, expected_value in criteria.items():

                actual_value = record.get(field)

                if isinstance(expected_value, str):

                    if (
                        not isinstance(actual_value, str)
                        or expected_value.casefold() not in actual_value.casefold()
                    ):
                        matches = False
                        break

                elif actual_value != expected_value:

                    matches = False
                    break

            if matches:
                results.append(record)

        return results
