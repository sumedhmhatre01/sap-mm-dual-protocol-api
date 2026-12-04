from datetime import datetime, timezone
from contextlib import ExitStack
from copy import deepcopy

from app.repositories import JSONRepository
from app.schemas.goods_receipt import GoodsReceiptCreate
from app.storage import JSONStorageManager


class GoodsReceiptService:

    def __init__(self):

        self.repository = JSONRepository(
            file_name="goods_receipts.json", id_field="goods_receipt_id"
        )

        self.po_repository = JSONRepository(
            file_name="purchase_orders.json", id_field="purchase_order_id"
        )

        self.pr_repository = JSONRepository(
            file_name="purchase_requisitions.json", id_field="purchase_requisition_id"
        )

        self.material_repository = JSONRepository(
            file_name="materials.json", id_field="material_id"
        )

        self.storage = JSONStorageManager()

    def create_goods_receipt(self, receipt_data: GoodsReceiptCreate):

        lock_files = [
            "counters.json",
            "goods_receipts.json",
            "inventory.json",
            "purchase_orders.json",
        ]

        with ExitStack() as stack:

            for file_name in lock_files:
                stack.enter_context(self.storage.file_lock(file_name))

            # ------------------------------------------
            # 1. Validate Purchase Order
            # ------------------------------------------

            purchase_order = self.po_repository.get_by_id(
                receipt_data.purchase_order_id
            )

            if not purchase_order:
                raise ValueError("Purchase Order not found.")

            if purchase_order["status"] not in ("OPEN", "PARTIALLY_RECEIVED"):
                raise ValueError(
                    "Goods Receipt is not allowed for this Purchase Order status."
                )

            # ------------------------------------------
            # 2. Get Plant Information
            # ------------------------------------------

            requisition = self.pr_repository.get_by_id(
                purchase_order["purchase_requisition_id"]
            )

            if not requisition:
                raise ValueError("Associated Purchase Requisition not found.")

            plant_code = requisition["plant_code"]

            # ------------------------------------------
            # 3. Validate Receipt Items
            # ------------------------------------------

            validated_items = self._validate_receipt_items(
                receipt_data.items, purchase_order, plant_code
            )

            # ------------------------------------------
            # 4. Read Original Data Snapshots
            # ------------------------------------------

            original_orders = deepcopy(self.po_repository.get_all())

            original_receipts = deepcopy(self.repository.get_all())

            original_inventory = deepcopy(self.storage.read_json("inventory.json", []))

            original_counters = deepcopy(self.storage.read_json("counters.json", {}))

            # ------------------------------------------
            # 5. Prepare Updated Data
            # ------------------------------------------

            counters = deepcopy(original_counters)

            counters["goods_receipt"] = counters.get("goods_receipt", 0) + 1

            goods_receipt_id = f"GR-{counters['goods_receipt']:06d}"

            updated_po = self._prepare_updated_purchase_order(
                purchase_order, validated_items
            )

            updated_inventory = self._prepare_updated_inventory(
                original_inventory, validated_items, plant_code, counters
            )

            goods_receipt = {
                "goods_receipt_id": goods_receipt_id,
                "purchase_order_id": receipt_data.purchase_order_id,
                "received_by": receipt_data.received_by,
                "posting_date": receipt_data.posting_date.isoformat(),
                "delivery_note": receipt_data.delivery_note,
                "description": receipt_data.description,
                "items": validated_items,
                "created_at": self._current_timestamp(),
            }

            updated_receipts = original_receipts + [goods_receipt]

            updated_orders = []

            for order in original_orders:

                if order["purchase_order_id"] == receipt_data.purchase_order_id:
                    updated_orders.append(updated_po)
                else:
                    updated_orders.append(order)

            # ------------------------------------------
            # 6. Save All Updated Data
            # ------------------------------------------

            try:

                self.storage.write_json("purchase_orders.json", updated_orders)

                self.storage.write_json("inventory.json", updated_inventory)

                self.storage.write_json("goods_receipts.json", updated_receipts)

                self.storage.write_json("counters.json", counters)

            except Exception:

                # Restore original snapshots
                self.storage.write_json("purchase_orders.json", original_orders)

                self.storage.write_json("inventory.json", original_inventory)

                self.storage.write_json("goods_receipts.json", original_receipts)

                self.storage.write_json("counters.json", original_counters)

                raise

            return goods_receipt

    # ==================================================
    # VALIDATE GOODS RECEIPT ITEMS
    # ==================================================

    def _validate_receipt_items(self, receipt_items, purchase_order, plant_code):

        validated_items = []
        current_receipt_quantities = {}

        po_items = purchase_order["items"]

        for receipt_item in receipt_items:

            material_code = receipt_item.material_code

            matching_items = [
                item for item in po_items if item["material_code"] == material_code
            ]

            if not matching_items:
                raise ValueError(
                    f"Material {material_code} is not part of the Purchase Order."
                )

            if len(matching_items) != 1:
                raise ValueError(
                    f"Purchase Order contains duplicate lines for material {material_code}. "
                    "This Goods Receipt implementation requires one PO line per material."
                )

            po_item = matching_items[0]

            materials = self.material_repository.search(
                {"material_code": material_code}
            )

            if not materials:
                raise ValueError(f"Material {material_code} not found.")

            material = materials[0]

            if material["status"] != "ACTIVE":
                raise ValueError(f"Material {material_code} is inactive.")

            storage_location_code = receipt_item.storage_location_code or po_item.get(
                "storage_location_code"
            )

            already_received = po_item.get("received_quantity", 0)

            current_receipt_quantities[material_code] = (
                current_receipt_quantities.get(material_code, 0) + receipt_item.quantity
            )

            total_received = (
                already_received + current_receipt_quantities[material_code]
            )

            ordered_quantity = po_item["quantity"]

            if total_received > ordered_quantity:
                raise ValueError(
                    f"Received quantity exceeds ordered quantity for material {material_code}."
                )

            remaining_quantity = ordered_quantity - total_received

            validated_items.append(
                {
                    "material_id": material["material_id"],
                    "material_code": material_code,
                    "material_name": material["material_name"],
                    "quantity": receipt_item.quantity,
                    "unit": po_item["unit"],
                    "storage_location_code": storage_location_code,
                    "plant_code": plant_code,
                    "item_text": receipt_item.item_text,
                    "purchase_order_item_quantity": ordered_quantity,
                    "remaining_quantity_after_receipt": remaining_quantity,
                }
            )

        return validated_items

    # ==================================================
    # UPDATE PURCHASE ORDER
    # ==================================================

    def _prepare_updated_purchase_order(self, purchase_order, receipt_items):

        updated_po = deepcopy(purchase_order)

        # Initialize receipt tracking for every PO item.
        for po_item in updated_po["items"]:

            po_item["received_quantity"] = po_item.get("received_quantity", 0)

            po_item["remaining_quantity"] = (
                po_item["quantity"] - po_item["received_quantity"]
            )

        # Apply current receipt quantities.
        for receipt_item in receipt_items:

            for po_item in updated_po["items"]:

                if po_item["material_code"] == receipt_item["material_code"]:

                    po_item["received_quantity"] += receipt_item["quantity"]

                    po_item["remaining_quantity"] = (
                        po_item["quantity"] - po_item["received_quantity"]
                    )

                    break

        all_completed = all(
            item["remaining_quantity"] == 0 for item in updated_po["items"]
        )

        any_received = any(
            item["received_quantity"] > 0 for item in updated_po["items"]
        )

        if all_completed:
            updated_po["status"] = "COMPLETED"

        elif any_received:
            updated_po["status"] = "PARTIALLY_RECEIVED"

        updated_po["updated_at"] = self._current_timestamp()

        return updated_po

    # ==================================================
    # UPDATE INVENTORY
    # ==================================================

    def _prepare_updated_inventory(
        self, inventory, receipt_items, plant_code, counters
    ):

        updated_inventory = deepcopy(inventory)

        for item in receipt_items:

            material_id = item["material_id"]

            storage_location_code = item["storage_location_code"]

            existing_record = next(
                (
                    record
                    for record in updated_inventory
                    if (
                        record.get("material_id") == material_id
                        and record.get("plant_code") == plant_code
                        and record.get("storage_location_code") == storage_location_code
                    )
                ),
                None,
            )

            if existing_record:

                if existing_record["unit"] != item["unit"]:
                    raise ValueError(
                        "Inventory unit mismatch for material "
                        f"{item['material_code']}."
                    )

                existing_record["quantity"] += item["quantity"]

                existing_record["updated_at"] = self._current_timestamp()

            else:

                counters["inventory"] = counters.get("inventory", 0) + 1

                inventory_id = f"INV-{counters['inventory']:06d}"

                updated_inventory.append(
                    {
                        "inventory_id": inventory_id,
                        "material_id": material_id,
                        "material_code": item["material_code"],
                        "material_name": item["material_name"],
                        "plant_code": plant_code,
                        "storage_location_code": storage_location_code,
                        "quantity": item["quantity"],
                        "unit": item["unit"],
                        "updated_at": self._current_timestamp(),
                    }
                )

        return updated_inventory

    # ==================================================
    # RETRIEVAL METHODS
    # ==================================================

    def get_all_goods_receipts(self):
        return self.repository.get_all()

    def get_goods_receipt_by_id(self, goods_receipt_id):
        return self.repository.get_by_id(goods_receipt_id)

    def get_inventory(self):
        return self.storage.read_json("inventory.json", [])

    def get_inventory_by_material(self, material_code):

        inventory = self.get_inventory()

        return [
            item for item in inventory if item.get("material_code") == material_code
        ]

    # ==================================================
    # UTILITY
    # ==================================================

    @staticmethod
    def _current_timestamp():

        return datetime.now(timezone.utc).isoformat()
