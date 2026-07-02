from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class WishlistAction(BaseModel):
    product_id: int


class CartItemCreate(BaseModel):
    product_id: int
    quantity: int = Field(ge=1, le=20)
    selected_size: str | None = None
    selected_color: str | None = None


class CartItemUpdate(BaseModel):
    quantity: int = Field(ge=1, le=20)


class CartItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product_id: int
    quantity: int
    selected_size: str | None = None
    selected_color: str | None = None
    product_name: str
    product_slug: str
    image_url: str | None = None
    unit_price: float
    line_total: float


class CartSummary(BaseModel):
    items: list[CartItemRead]
    subtotal: float
    tax: float
    discount: float
    total: float
    applied_coupon_code: str | None = None


class CouponCreate(BaseModel):
    code: str
    coupon_type: str
    value: float = Field(gt=0)
    min_order_value: float = Field(ge=0, default=0)
    usage_limit: int | None = Field(default=None, ge=1)
    expires_at: datetime | None = None
    is_active: bool = True


class CouponRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    public_id: str
    code: str
    coupon_type: str
    value: float
    min_order_value: float
    usage_limit: int | None = None
    used_count: int
    expires_at: datetime | None = None
    is_active: bool
    created_at: datetime
    updated_at: datetime


class CheckoutRequest(BaseModel):
    shipping_address_id: int | None = None
    billing_address_id: int | None = None
    shipping_address: dict | None = None
    billing_address: dict | None = None
    delivery_type: str = "home_delivery"
    coupon_code: str | None = None
    payment_provider: str = "cod"


class OrderItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product_id: int
    quantity: int
    unit_price: float
    total_price: float
    size: str | None
    color: str | None


class OrderRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    public_id: str
    order_number: str
    customer_id: int
    assigned_employee_id: int | None = None
    status: str
    payment_status: str
    delivery_type: str
    payment_provider: str | None = None
    payment_reference: str | None = None
    subtotal: float
    tax: float
    discount: float
    total: float
    invoice_url: str | None = None
    items: list[OrderItemRead]
    created_at: datetime
    updated_at: datetime


class OrderManagementRead(OrderRead):
    customer_name: str | None = None
    customer_email: str | None = None
    assigned_employee_name: str | None = None


class AdminOrderItemCreate(BaseModel):
    product_id: int
    quantity: int = Field(ge=1, le=50)
    size: str | None = None
    color: str | None = None


class AdminOrderCreate(BaseModel):
    customer_id: int
    items: list[AdminOrderItemCreate]
    shipping_address_id: int | None = None
    billing_address_id: int | None = None
    delivery_type: str = "home_delivery"
    coupon_code: str | None = None
    payment_provider: str = "cod"
    payment_status: str = "pending"
    status: str = "pending"
    assigned_employee_id: int | None = None


class AdminOrderUpdate(BaseModel):
    status: str | None = None
    payment_status: str | None = None
    delivery_type: str | None = None
    payment_provider: str | None = None
    payment_reference: str | None = None
    assigned_employee_id: int | None = None
    coupon_code: str | None = None


class OrderStatusUpdate(BaseModel):
    status: str


class AssignOrderRequest(BaseModel):
    employee_id: int


class PaymentIntentRequest(BaseModel):
    order_id: int
    provider: str = "stripe"


class PaymentWebhookPayload(BaseModel):
    provider: str
    payload: dict
    signature: str | None = None
