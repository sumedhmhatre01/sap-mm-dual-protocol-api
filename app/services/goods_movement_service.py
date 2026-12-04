from datetime import datetime, timezone
from contextlib import ExitStack
from copy import deepcopy

from app.repositories import JSONRepository
from app.schemas.goods_movement import GoodsMovementCreate
from app.storage import JSONStorageManager


class GoodsMovementService:

    def __init__(self):

        self.repository = JSONRepository(
            file_name="goods_movements.json", id_field="goods_movement_id"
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
    # CREATE GOODS MOVEMENT - GOODS ISSUE
    # ==================================================

    def create_goods_movement(self, movement_data: GoodsMovementCreate):

        lock_files = ["counters.json", "goods_movements.json", "inventory.json"]

        with ExitStack() as stack:

            for file_name in lock_files:
                stack.enter_context(self.storage.file_lock(file_name))

            # ------------------------------------------
            # 1. Validate Movement Type
            # ------------------------------------------

            if movement_data.movement_type != "GOODS_ISSUE":
                raise ValueError("Only GOODS_ISSUE movement type is supported.")

            # ------------------------------------------
            # 2. Validate Material
            # ------------------------------------------

            materials = self.material_repository.search(
                {"material_code": movement_data.material_code}
            )

            if not materials:
                raise ValueError("Material not found.")

            material = materials[0]

            if material["status"] != "ACTIVE":
                raise ValueError("Material is inactive.")

            if material["base_unit"] != movement_data.unit:
                raise ValueError(
                    "Unit mismatch for material " f"{movement_data.material_code}."
                )

            # ------------------------------------------
            # 3. Validate Plant
            # ------------------------------------------

            plants = self.plant_repository.search(
                {"plant_code": movement_data.plant_code}
            )

            if not plants:
                raise ValueError("Plant not found.")

            plant = plants[0]

            if plant["status"] != "ACTIVE":
                raise ValueError("Plant is inactive.")

            # ------------------------------------------
            # 4. Validate Storage Location
            # ------------------------------------------

            storage_locations = self.storage_location_repository.search(
                {"storage_location_code": movement_data.storage_location_code}
            )

            if not storage_locations:
                raise ValueError("Storage Location not found.")

            storage_location = storage_locations[0]

            if storage_location["status"] != "ACTIVE":
                raise ValueError("Storage Location is inactive.")

            if storage_location["plant_code"] != movement_data.plant_code:
                raise ValueError(
                    "Storage Location does not belong to the specified Plant."
                )

            # ------------------------------------------
            # 5. Read Inventory
            # ------------------------------------------

            inventory = self.storage.read_json("inventory.json", [])

            inventory_record = next(
                (
                    record
                    for record in inventory
                    if (
                        record.get("material_code") == movement_data.material_code
                        and record.get("plant_code") == movement_data.plant_code
                        and record.get("storage_location_code")
                        == movement_data.storage_location_code
                    )
                ),
                None,
            )

            if not inventory_record:
                raise ValueError(
                    "Inventory record not found for the specified material, plant and storage location."
                )

            if inventory_record["unit"] != movement_data.unit:
                raise ValueError("Inventory unit mismatch.")

            # ------------------------------------------
            # 6. Check Available Quantity
            # ------------------------------------------

            available_quantity = inventory_record["quantity"]

            if movement_data.quantity > available_quantity:
                raise ValueError(
                    "Insufficient inventory quantity. "
                    f"Available: {available_quantity}, "
                    f"Requested: {movement_data.quantity}."
                )

            # ------------------------------------------
            # 7. Prepare Updated Data
            # ------------------------------------------

            original_inventory = deepcopy(inventory)

            original_movements = deepcopy(self.repository.get_all())

            original_counters = deepcopy(self.storage.read_json("counters.json", {}))

            updated_inventory = deepcopy(inventory)

            updated_inventory_record = next(
                record
                for record in updated_inventory
                if record["inventory_id"] == inventory_record["inventory_id"]
            )

            updated_inventory_record["quantity"] -= movement_data.quantity

            updated_inventory_record["updated_at"] = self._current_timestamp()

            counters = deepcopy(original_counters)

            counters["goods_movement"] = counters.get("goods_movement", 0) + 1

            goods_movement_id = f"GM-{counters['goods_movement']:06d}"

            goods_movement = {
                "goods_movement_id": goods_movement_id,
                "movement_type": movement_data.movement_type,
                "movement_date": movement_data.movement_date.isoformat(),
                "reference_document": movement_data.reference_document,
                "performed_by": movement_data.performed_by,
                "description": movement_data.description,
                "material_id": material["material_id"],
                "material_code": material["material_code"],
                "material_name": material["material_name"],
                "plant_code": movement_data.plant_code,
                "storage_location_code": movement_data.storage_location_code,
                "quantity": movement_data.quantity,
                "unit": movement_data.unit,
                "created_at": self._current_timestamp(),
            }

            updated_movements = original_movements + [goods_movement]

            # ------------------------------------------
            # 8. Save Updated Data
            # ------------------------------------------

            try:

                self.storage.write_json("inventory.json", updated_inventory)

                self.storage.write_json("goods_movements.json", updated_movements)

                self.storage.write_json("counters.json", counters)

            except Exception:

                self.storage.write_json("inventory.json", original_inventory)

                self.storage.write_json("goods_movements.json", original_movements)

                self.storage.write_json("counters.json", original_counters)

                raise

            return goods_movement

    # ==================================================
    # RETRIEVAL METHODS
    # ==================================================

    def get_all_goods_movements(self):
        return self.repository.get_all()

    def get_goods_movement_by_id(self, goods_movement_id):
        return self.repository.get_by_id(goods_movement_id)

    # ==================================================
    # UTILITY
    # ==================================================

    @staticmethod
    def _current_timestamp():

        return datetime.now(timezone.utc).isoformat()
