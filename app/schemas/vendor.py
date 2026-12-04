from pydantic import BaseModel, Field, ConfigDict, EmailStr
from typing import Optional


class VendorCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    vendor_code: str = Field(min_length=1, max_length=40)
    vendor_name: str = Field(min_length=1, max_length=100)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(default=None, max_length=20)
    address: Optional[str] = Field(default=None, max_length=300)
    country: Optional[str] = Field(default=None, max_length=60)


class VendorUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    vendor_name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(default=None, max_length=20)
    address: Optional[str] = Field(default=None, max_length=300)
    country: Optional[str] = Field(default=None, max_length=60)
    status: Optional[str] = Field(default=None, pattern="^(ACTIVE|INACTIVE)$")
