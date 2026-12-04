from datetime import datetime, timezone
from contextlib import ExitStack
from copy import deepcopy

from app.repositories import JSONRepository
from app.schemas.stock_transfer import StockTransferCreate
from app.storage import JSONStorageManager


class StockTransferService:

    def __init__(self):

        self.repository = JSONRepository(
            file_name="stock_transfers.json", id_field="stock_transfer_id"
        )

        self.material_repository = JSONRepository(
            file_name="materials.json", id_field="material_id"
        )

        self.plant_repository = JSONRepository(
            file_name="plants.json", id_field="plant_id"
        )

        self.storage_location_repository = JSONRepository(
            file_name="storage_locations.json", id_field="storage_location_id"
        )

        self.storage = JSONStorageManager()

    # ==================================================
    # CREATE STOCK TRANSFER
    # ==================================================

    def create_stock_transfer(self, transfer_data: StockTransferCreate):

        lock_files = ["counters.json", "inventory.json", "stock_transfers.json"]

        with ExitStack() as stack:

            for file_name in lock_files:
                stack.enter_context(self.storage.file_lock(file_name))

            # ------------------------------------------
            # 1. Validate Source and Destination
            # ------------------------------------------

            source_key = (
                transfer_data.source_plant_code,
                transfer_data.source_storage_location_code,
            )

            destination_key = (
                transfer_data.destination_plant_code,
                transfer_data.destination_storage_location_code,
            )

            if source_key == destination_key:
                raise ValueError("Source and destination cannot be the same.")

            # ------------------------------------------
            # 2. Validate Material
            # ------------------------------------------

            materials = self.material_repository.search(
                {"material_code": transfer_data.material_code}
            )

            if not materials:
                raise ValueError("Material not found.")

            material = materials[0]

            if material["status"] != "ACTIVE":
                raise ValueError("Material is inactive.")

            if material["base_unit"] != transfer_data.unit:
                raise ValueError(
                    "Unit mismatch for material " f"{transfer_data.material_code}."
                )

            # ------------------------------------------
            # 3. Validate Source Plant
            # ------------------------------------------

            source_plants = self.plant_repository.search(
                {"plant_code": transfer_data.source_plant_code}
            )

            if not source_plants:
                raise ValueError("Source Plant not found.")

            if source_plants[0]["status"] != "ACTIVE":
                raise ValueError("Source Plant is inactive.")

            # ------------------------------------------
            # 4. Validate Destination Plant
            # ------------------------------------------

            destination_plants = self.plant_repository.search(
                {"plant_code": transfer_data.destination_plant_code}
            )

            if not destination_plants:
                raise ValueError("Destination Plant not found.")

            if destination_plants[0]["status"] != "ACTIVE":
                raise ValueError("Destination Plant is inactive.")

            # ------------------------------------------
            # 5. Validate Source Storage Location
            # ------------------------------------------

            source_locations = self.storage_location_repository.search(
                {"storage_location_code": transfer_data.source_storage_location_code}
            )

            if not source_locations:
                raise ValueError("Source Storage Location not found.")

            source_location = source_locations[0]

            if source_location["status"] != "ACTIVE":
                raise ValueError("Source Storage Location is inactive.")

            if source_location["plant_code"] != transfer_data.source_plant_code:
                raise ValueError(
                    "Source Storage Location does not belong to the Source Plant."
                )

            # ------------------------------------------
            # 6. Validate Destination Storage Location
            # ------------------------------------------

            destination_locations = self.storage_location_repository.search(
                {
                    "storage_location_code": transfer_data.destination_storage_location_code
                }
            )

            if not destination_locations:
                raise ValueError("Destination Storage Location not found.")

            destination_location = destination_locations[0]

            if destination_location["status"] != "ACTIVE":
                raise ValueError("Destination Storage Location is inactive.")

            if (
                destination_location["plant_code"]
                != transfer_data.destination_plant_code
            ):
                raise ValueError(
                    "Destination Storage Location does not belong to the Destination Plant."
                )

            # ------------------------------------------
            # 7. Read Inventory
            # ------------------------------------------

            inventory = self.storage.read_json("inventory.json", [])

            source_inventory = next(
                (
                    record
                    for record in inventory
                    if (
                        record.get("material_code") == transfer_data.material_code
                        and record.get("plant_code") == transfer_data.source_plant_code
                        and record.get("storage_location_code")
                        == transfer_data.source_storage_location_code
                    )
                ),
                None,
            )

            if not source_inventory:
                raise ValueError("Source inventory record not found.")

            if source_inventory["unit"] != transfer_data.unit:
                raise ValueError("Source inventory unit mismatch.")

            # ------------------------------------------
            # 8. Validate Available Quantity
            # ------------------------------------------

            available_quantity = source_inventory["quantity"]

            if transfer_data.quantity > available_quantity:
                raise ValueError(
                    "Insufficient source inventory quantity. "
                    f"Available: {available_quantity}, "
                    f"Requested: {transfer_data.quantity}."
                )

            # ------------------------------------------
            # 9. Find Destination Inventory
            # ------------------------------------------

            destination_inventory = next(
                (
                    record
                    for record in inventory
                    if (
                        record.get("material_code") == transfer_data.material_code
                        and record.get("plant_code")
                        == transfer_data.destination_plant_code
                        and record.get("storage_location_code")
                        == transfer_data.destination_storage_location_code
                    )
                ),
                None,
            )

            if destination_inventory:

                if destination_inventory["unit"] != transfer_data.unit:
                    raise ValueError("Destination inventory unit mismatch.")

            # ------------------------------------------
            # 10. Prepare Original Snapshots
            # ------------------------------------------

            original_inventory = deepcopy(inventory)

            original_transfers = deepcopy(self.repository.get_all())

            original_counters = deepcopy(self.storage.read_json("counters.json", {}))

            # ------------------------------------------
            # 11. Prepare Updated Inventory
            # ------------------------------------------

            updated_inventory = deepcopy(inventory)

            updated_source = next(
                record
                for record in updated_inventory
                if record["inventory_id"] == source_inventory["inventory_id"]
            )

            updated_source["quantity"] -= transfer_data.quantity

            updated_source["updated_at"] = self._current_timestamp()

            counters = deepcopy(original_counters)

            if destination_inventory:

                updated_destination = next(
                    record
                    for record in updated_inventory
                    if record["inventory_id"] == destination_inventory["inventory_id"]
                )

                updated_destination["quantity"] += transfer_data.quantity

                updated_destination["updated_at"] = self._current_timestamp()

            else:

                counters["inventory"] = counters.get("inventory", 0) + 1

                inventory_id = f"INV-{counters['inventory']:06d}"

                updated_inventory.append(
                    {
                        "inventory_id": inventory_id,
                        "material_id": material["material_id"],
                        "material_code": material["material_code"],
                        "material_name": material["material_name"],
                        "plant_code": transfer_data.destination_plant_code,
                        "storage_location_code": transfer_data.destination_storage_location_code,
                        "quantity": transfer_data.quantity,
                        "unit": transfer_data.unit,
                        "updated_at": self._current_timestamp(),
                    }
                )

            # ------------------------------------------
            # 12. Generate Transfer ID
            # ------------------------------------------

            counters["stock_transfer"] = counters.get("stock_transfer", 0) + 1

            stock_transfer_id = f"ST-{counters['stock_transfer']:06d}"

            # ------------------------------------------
            # 13. Prepare Transfer Record
            # ------------------------------------------

            stock_transfer = {
                "stock_transfer_id": stock_transfer_id,
                "transfer_date": transfer_data.transfer_date.isoformat(),
                "material_id": material["material_id"],
                "material_code": material["material_code"],
                "material_name": material["material_name"],
                "source_plant_code": transfer_data.source_plant_code,
                "source_storage_location_code": transfer_data.source_storage_location_code,
                "destination_plant_code": transfer_data.destination_plant_code,
                "destination_storage_location_code": transfer_data.destination_storage_location_code,
                "quantity": transfer_data.quantity,
                "unit": transfer_data.unit,
                "transferred_by": transfer_data.transferred_by,
                "reference_document": transfer_data.reference_document,
                "description": transfer_data.description,
                "created_at": self._current_timestamp(),
            }

            updated_transfers = original_transfers + [stock_transfer]

            # ------------------------------------------
            # 14. Save Updated Data
            # ------------------------------------------

            try:

                self.storage.write_json("inventory.json", updated_inventory)

                self.storage.write_json("stock_transfers.json", updated_transfers)

                self.storage.write_json("counters.json", counters)

            except Exception:

                self.storage.write_json("inventory.json", original_inventory)

                self.storage.write_json("stock_transfers.json", original_transfers)

                self.storage.write_json("counters.json", original_counters)

                raise

            return stock_transfer

    # ==================================================
    # RETRIEVAL METHODS
    # ==================================================

    def get_all_stock_transfers(self):
        return self.repository.get_all()

    def get_stock_transfer_by_id(self, stock_transfer_id):
        return self.repository.get_by_id(stock_transfer_id)

    # ==================================================
    # UTILITY
    # ==================================================

    @staticmethod
    def _current_timestamp():

        return datetime.now(timezone.utc).isoformat()
