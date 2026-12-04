from datetime import date
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class GoodsReceiptItemCreate(BaseModel):

    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    material_code: str = Field(min_length=1, max_length=40)

    quantity: float = Field(gt=0, allow_inf_nan=False)

    storage_location_code: Optional[str] = Field(default=None, max_length=20)

    item_text: Optional[str] = Field(default=None, max_length=300)


class GoodsReceiptCreate(BaseModel):

    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    purchase_order_id: str = Field(min_length=1, max_length=40)

    received_by: str = Field(min_length=1, max_length=100)

    posting_date: date

    delivery_note: Optional[str] = Field(default=None, max_length=100)

    description: Optional[str] = Field(default=None, max_length=500)

    items: list[GoodsReceiptItemCreate] = Field(min_length=1)
