from datetime import date
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class PurchaseRequisitionItemCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    material_code: str = Field(min_length=1, max_length=40)

    quantity: float = Field(gt=0, allow_inf_nan=False)

    unit: str = Field(min_length=1, max_length=10)

    storage_location_code: Optional[str] = Field(default=None, max_length=20)

    item_text: Optional[str] = Field(default=None, max_length=300)


class PurchaseRequisitionCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    requisition_type: str = Field(default="NB", min_length=1, max_length=10)

    requested_by: str = Field(min_length=1, max_length=100)

    plant_code: str = Field(min_length=1, max_length=20)

    required_date: date

    description: Optional[str] = Field(default=None, max_length=500)

    items: list[PurchaseRequisitionItemCreate] = Field(min_length=1)


class PurchaseRequisitionUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    requested_by: Optional[str] = Field(default=None, min_length=1, max_length=100)

    required_date: Optional[date] = None

    description: Optional[str] = Field(default=None, max_length=500)

    items: Optional[list[PurchaseRequisitionItemCreate]] = Field(
        default=None, min_length=1
    )
