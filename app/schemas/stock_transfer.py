from datetime import date
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class StockTransferCreate(BaseModel):

    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    transfer_date: date

    material_code: str = Field(min_length=1, max_length=40)

    source_plant_code: str = Field(min_length=1, max_length=20)

    source_storage_location_code: str = Field(min_length=1, max_length=20)

    destination_plant_code: str = Field(min_length=1, max_length=20)

    destination_storage_location_code: str = Field(min_length=1, max_length=20)

    quantity: float = Field(gt=0, allow_inf_nan=False)

    unit: str = Field(min_length=1, max_length=10)

    transferred_by: str = Field(min_length=1, max_length=100)

    reference_document: Optional[str] = Field(default=None, max_length=50)

    description: Optional[str] = Field(default=None, max_length=500)
