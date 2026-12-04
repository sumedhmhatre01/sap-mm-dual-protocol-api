from pydantic import BaseModel, Field, ConfigDict
from typing import Optional


class MaterialCreate(BaseModel):
    model_config = ConfigDict(
    str_strip_whitespace=True,
    extra="forbid",
)

    material_code: str = Field(min_length=1, max_length=40)
    material_name: str = Field(min_length=1, max_length=100)
    material_type: str = Field(min_length=1, max_length=20)
    base_unit: str = Field(min_length=1, max_length=10)
    description: Optional[str] = Field(default=None, max_length=500)


class MaterialUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    material_name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    material_type: Optional[str] = Field(default=None, min_length=1, max_length=20)
    base_unit: Optional[str] = Field(default=None, min_length=1, max_length=10)
    description: Optional[str] = Field(default=None, max_length=500)
    status: Optional[str] = Field(default=None, pattern="^(ACTIVE|INACTIVE)$")
