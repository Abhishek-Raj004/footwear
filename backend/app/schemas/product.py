from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class CategoryBase(BaseModel):
    name: str
    slug: str
    description: str | None = None
    image_url: str | None = None
    is_active: bool = True


class CategoryCreate(CategoryBase):
    pass


class CategoryUpdate(BaseModel):
    name: str | None = None
    slug: str | None = None
    description: str | None = None
    image_url: str | None = None
    is_active: bool | None = None


class CategoryRead(CategoryBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    public_id: str
    created_at: datetime
    updated_at: datetime


class ProductImageRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    image_url: str
    alt_text: str | None = None
    sort_order: int


class ProductBase(BaseModel):
    name: str
    slug: str
    description: str
    sku: str
    category_id: int
    brand: str
    price: float = Field(gt=0)
    discount_price: float | None = Field(default=None, gt=0)
    stock_quantity: int = Field(ge=0)
    low_stock_threshold: int = Field(ge=0, default=5)
    sizes: list[str] = Field(default_factory=list)
    colors: list[str] = Field(default_factory=list)
    is_active: bool = True


class ProductCreate(ProductBase):
    image_urls: list[str] = Field(default_factory=list)


class ProductUpdate(BaseModel):
    name: str | None = None
    slug: str | None = None
    description: str | None = None
    sku: str | None = None
    category_id: int | None = None
    brand: str | None = None
    price: float | None = Field(default=None, gt=0)
    discount_price: float | None = Field(default=None, gt=0)
    stock_quantity: int | None = Field(default=None, ge=0)
    low_stock_threshold: int | None = Field(default=None, ge=0)
    sizes: list[str] | None = None
    colors: list[str] | None = None
    is_active: bool | None = None
    image_urls: list[str] | None = None


class ProductRead(ProductBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    public_id: str
    rating_avg: float
    rating_count: int
    sold_count: int
    images: list[ProductImageRead] = Field(default_factory=list)
    low_stock: bool = False
    created_at: datetime
    updated_at: datetime


class ProductFilterParams(BaseModel):
    category: str | None = None
    min_price: float | None = None
    max_price: float | None = None
    size: str | None = None
    color: str | None = None
    brand: str | None = None
    rating: float | None = None
    search: str | None = None
    sort: str = "newest"
    page: int = 1
    page_size: int = 10
