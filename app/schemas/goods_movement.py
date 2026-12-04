from datetime import date
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class GoodsMovementCreate(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    movement_type: str = Field(
        min_length=1,
        max_length=20,
    )

    movement_date: date

    reference_document: Optional[str] = Field(
        default=None,
        max_length=50,
    )

    performed_by: str = Field(
        min_length=1,
        max_length=100,
    )

    description: Optional[str] = Field(
        default=None,
        max_length=500,
    )

    material_code: str = Field(
        min_length=1,
        max_length=40,
    )

    plant_code: str = Field(
        min_length=1,
        max_length=20,
    )

    storage_location_code: Optional[str] = Field(
        default=None,
        max_length=20,
    )

    quantity: float = Field(
        gt=0,
        allow_inf_nan=False,
    )

    unit: str = Field(
        min_length=1,
        max_length=10,
    )
