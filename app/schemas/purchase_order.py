from datetime import date
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class PurchaseOrderItemCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    material_code: str = Field(min_length=1, max_length=40)

    quantity: float = Field(gt=0, allow_inf_nan=False)

    unit: str = Field(min_length=1, max_length=10)

    unit_price: float = Field(ge=0, allow_inf_nan=False)

    storage_location_code: Optional[str] = Field(default=None, max_length=20)

    item_text: Optional[str] = Field(default=None, max_length=300)


class PurchaseOrderCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    purchase_requisition_id: str = Field(min_length=1, max_length=40)

    vendor_code: str = Field(min_length=1, max_length=40)

    purchasing_organization: str = Field(min_length=1, max_length=20)

    purchasing_group: str = Field(min_length=1, max_length=20)

    company_code: str = Field(min_length=1, max_length=20)

    order_date: date

    delivery_date: date

    currency: str = Field(
    default="INR",
    pattern="^[A-Z]{3}$",
)

    description: Optional[str] = Field(default=None, max_length=500)

    items: list[PurchaseOrderItemCreate] = Field(min_length=1)


class PurchaseOrderUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    delivery_date: Optional[date] = None

    description: Optional[str] = Field(default=None, max_length=500)
