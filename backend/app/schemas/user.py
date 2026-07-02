from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class AddressBase(BaseModel):
    label: str = "home"
    line1: str
    line2: str | None = None
    city: str
    state: str
    country: str = "India"
    postal_code: str
    is_default_shipping: bool = False
    is_default_billing: bool = False


class AddressCreate(AddressBase):
    pass


class AddressRead(AddressBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime


class UserBase(BaseModel):
    name: str
    email: str
    phone: str | None = None


class UserRead(UserBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    public_id: str
    role: str
    is_active: bool
    is_verified: bool
    is_blocked: bool
    employee_id: str | None = None
    created_at: datetime
    updated_at: datetime


class UserUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=120)
    phone: str | None = None


class EmployeeCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    email: str
    phone: str | None = None


class EmployeeUpdate(BaseModel):
    name: str | None = None
    phone: str | None = None
    is_active: bool | None = None
    is_blocked: bool | None = None


class CustomerSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    public_id: str
    name: str
    email: str
    phone: str | None
    is_active: bool
    is_verified: bool
    is_blocked: bool
    total_orders: int = 0
    total_spending: float = 0


class CustomerCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    email: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=8, max_length=128)
    phone: str | None = None
    is_active: bool = True
    is_verified: bool = True


class CustomerAdminUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=120)
    email: str | None = Field(default=None, min_length=3, max_length=255)
    phone: str | None = None
    is_active: bool | None = None
    is_blocked: bool | None = None
