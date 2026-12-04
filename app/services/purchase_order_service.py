from datetime import datetime, timezone

from app.repositories import JSONRepository
from app.schemas.purchase_order import (
    PurchaseOrderCreate,
    PurchaseOrderUpdate,
)
from app.storage import JSONStorageManager


class PurchaseOrderService:

    def __init__(self):
        self.repository = JSONRepository(
            file_name="purchase_orders.json",
            id_field="purchase_order_id",
        )

        self.pr_repository = JSONRepository(
            file_name="purchase_requisitions.json",
            id_field="purchase_requisition_id",
        )

        self.vendor_repository = JSONRepository(
            file_name="vendors.json",
            id_field="vendor_id",
        )

        self.material_repository = JSONRepository(
            file_name="materials.json",
            id_field="material_id",
        )

        self.goods_receipt_repository = JSONRepository(
            file_name="goods_receipts.json",
            id_field="goods_receipt_id",
        )

        self.storage = JSONStorageManager()

    # --------------------------------------------------
    # CREATE PURCHASE ORDER
    # --------------------------------------------------

    def create_purchase_order(self, order_data: PurchaseOrderCreate):

        with self.storage.file_lock("purchase_orders.json"):

            # Validate dates
            if order_data.delivery_date < order_data.order_date:
                raise ValueError("Delivery date cannot be earlier than order date.")

            # Validate Purchase Requisition
            requisition = self.pr_repository.get_by_id(
                order_data.purchase_requisition_id
            )

            if not requisition:
                raise ValueError("Purchase Requisition not found.")

            if requisition["status"] != "APPROVED":
                raise ValueError(
                    "Purchase Order can only be created "
                    "for an approved Purchase Requisition."
                )

            # Validate Vendor
            vendors = self.vendor_repository.search(
                {"vendor_code": order_data.vendor_code}
            )

            if not vendors:
                raise ValueError("Vendor not found.")

            vendor = vendors[0]

            if vendor["status"] != "ACTIVE":
                raise ValueError("Vendor is not active.")

            # Validate items and cumulative quantities
            validated_items = self._validate_items(
                order_data.items,
                requisition,
                order_data.purchase_requisition_id,
            )

            # Generate Purchase Order ID
            purchase_order_id = self._generate_order_id()

            # Calculate total amount
            total_amount = sum(item["total_price"] for item in validated_items)

            purchase_order = {
                "purchase_order_id": purchase_order_id,
                "purchase_requisition_id": (order_data.purchase_requisition_id),
                "vendor_id": vendor["vendor_id"],
                "vendor_code": vendor["vendor_code"],
                "vendor_name": vendor["vendor_name"],
                "purchasing_organization": (order_data.purchasing_organization),
                "purchasing_group": order_data.purchasing_group,
                "company_code": order_data.company_code,
                "order_date": order_data.order_date.isoformat(),
                "delivery_date": order_data.delivery_date.isoformat(),
                "currency": order_data.currency.upper(),
                "description": order_data.description,
                "items": validated_items,
                "total_amount": round(total_amount, 2),
                "status": "OPEN",
                "created_at": self._current_timestamp(),
                "updated_at": None,
            }

            return self.repository.create(purchase_order)

    # --------------------------------------------------
    # VALIDATE PURCHASE ORDER ITEMS
    # --------------------------------------------------

    def _validate_items(self, items, requisition, requisition_id):

        approved_quantities = {}

        # Collect approved PR quantities
        for pr_item in requisition["items"]:

            material_code = pr_item["material_code"]

            approved_quantities[material_code] = (
                approved_quantities.get(material_code, 0) + pr_item["quantity"]
            )

        # Collect quantities already ordered in previous POs
        previously_ordered = {}

        existing_orders = self.repository.get_all()

        for existing_order in existing_orders:

            if existing_order.get("purchase_requisition_id") != requisition_id:
                continue

            for existing_item in existing_order.get("items", []):

                material_code = existing_item["material_code"]

                previously_ordered[material_code] = (
                    previously_ordered.get(material_code, 0) + existing_item["quantity"]
                )

        # Validate current PO items
        current_ordered = {}
        validated_items = []

        for item in items:

            material_code = item.material_code

            # Validate material existence
            materials = self.material_repository.search(
                {"material_code": material_code}
            )

            if not materials:
                raise ValueError(f"Material {material_code} not found.")

            material = materials[0]

            # Validate material status
            if material["status"] != "ACTIVE":
                raise ValueError(f"Material {material_code} is inactive.")

            # Validate unit
            if item.unit != material["base_unit"]:
                raise ValueError(f"Unit mismatch for material {material_code}.")

            # Validate material belongs to approved PR
            if material_code not in approved_quantities:
                raise ValueError(
                    f"Material {material_code} " "is not part of the approved PR."
                )

            # Accumulate quantities in current PO
            current_ordered[material_code] = (
                current_ordered.get(material_code, 0) + item.quantity
            )

            total_ordered = (
                previously_ordered.get(material_code, 0)
                + current_ordered[material_code]
            )

            # Prevent cumulative quantity from exceeding PR quantity
            if total_ordered > approved_quantities[material_code]:
                raise ValueError(
                    f"Total ordered quantity exceeds approved PR "
                    f"quantity for material {material_code}."
                )

            # Calculate item total
            item_total = round(
                item.quantity * item.unit_price,
                2,
            )

            validated_items.append(
                {
                    "material_id": material["material_id"],
                    "material_code": material["material_code"],
                    "material_name": material["material_name"],
                    "quantity": item.quantity,
                    "unit": item.unit,
                    "unit_price": item.unit_price,
                    "total_price": item_total,
                    "storage_location_code": (item.storage_location_code),
                    "item_text": item.item_text,
                }
            )

        return validated_items

    # --------------------------------------------------
    # GET ALL PURCHASE ORDERS
    # --------------------------------------------------

    def get_all_purchase_orders(self):

        return self.repository.get_all()

    # --------------------------------------------------
    # GET PURCHASE ORDER BY ID
    # --------------------------------------------------

    def get_purchase_order_by_id(self, purchase_order_id):

        return self.repository.get_by_id(purchase_order_id)

    # --------------------------------------------------
    # UPDATE PURCHASE ORDER
    # --------------------------------------------------

    def update_purchase_order(
        self,
        purchase_order_id: str,
        update_data: PurchaseOrderUpdate,
    ):

        with self.storage.file_lock("purchase_orders.json"):

            purchase_order = self.repository.get_by_id(purchase_order_id)

            if not purchase_order:
                raise ValueError("Purchase Order not found.")

            if purchase_order["status"] != "OPEN":
                raise ValueError("Only OPEN Purchase Orders can be updated.")

            update_fields = update_data.model_dump(
                exclude_unset=True,
                mode="json",
            )

            if not update_fields:
                raise ValueError("No update fields were provided.")

            purchase_order.update(update_fields)

            purchase_order["updated_at"] = self._current_timestamp()

            return self.repository.update(
                purchase_order_id,
                purchase_order,
            )

    # --------------------------------------------------
    # DELETE PURCHASE ORDER
    # --------------------------------------------------

    def delete_purchase_order(self, purchase_order_id: str):

        # Lock both files while checking and deleting.
        with self.storage.file_lock("goods_receipts.json"):

            with self.storage.file_lock("purchase_orders.json"):

                purchase_order = self.repository.get_by_id(purchase_order_id)

                if purchase_order is None:
                    return None

                # Only OPEN Purchase Orders can be deleted.
                if purchase_order["status"] != "OPEN":
                    raise ValueError("Only OPEN Purchase Orders can be deleted.")

                # Check whether any Goods Receipt references this PO.
                goods_receipts = self.goods_receipt_repository.get_all()

                has_goods_receipts = any(
                    receipt.get("purchase_order_id") == purchase_order_id
                    for receipt in goods_receipts
                )

                if has_goods_receipts:
                    raise ValueError(
                        "Purchase Order cannot be deleted because "
                        "Goods Receipts reference it."
                    )

                deleted_order = self.repository.delete(purchase_order_id)

                return deleted_order

    # --------------------------------------------------
    # GENERATE PURCHASE ORDER NUMBER
    # --------------------------------------------------

    def _generate_order_id(self):

        with self.storage.file_lock("counters.json"):

            counters = self.storage.read_json("counters.json")

            counter = counters.get("purchase_order", 0) + 1

            counters["purchase_order"] = counter

            self.storage.write_json(
                "counters.json",
                counters,
            )

            return f"PO-{counter:06d}"

    # --------------------------------------------------
    # CURRENT UTC TIMESTAMP
    # --------------------------------------------------

    @staticmethod
    def _current_timestamp():

        return datetime.now(timezone.utc).isoformat()
