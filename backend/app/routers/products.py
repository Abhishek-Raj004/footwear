from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth.dependencies import require_roles
from app.database.session import get_db
from app.models.product import Product
from app.models.user import User
from app.schemas.product import ProductCreate, ProductFilterParams, ProductRead, ProductUpdate
from app.services.product_service import ProductService
from app.utils.enums import UserRole
from app.utils.pagination import PaginatedResponse

router = APIRouter(prefix="/products", tags=["Products"])


def _build_filter_params(
    category: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    size: str | None = None,
    color: str | None = None,
    brand: str | None = None,
    rating: float | None = None,
    search: str | None = None,
    sort: str = "newest",
    page: int = 1,
    page_size: int = 10,
) -> ProductFilterParams:
    return ProductFilterParams(
        category=category,
        min_price=min_price,
        max_price=max_price,
        size=size,
        color=color,
        brand=brand,
        rating=rating,
        search=search,
        sort=sort,
        page=page,
        page_size=page_size,
    )


@router.get("", response_model=PaginatedResponse[ProductRead])
def list_products(
    category: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    size: str | None = None,
    color: str | None = None,
    brand: str | None = None,
    rating: float | None = None,
    search: str | None = None,
    sort: str = Query(default="newest", pattern="^(newest|price_asc|price_desc|best_selling)$"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
) -> PaginatedResponse[ProductRead]:
    params = _build_filter_params(
        category=category,
        min_price=min_price,
        max_price=max_price,
        size=size,
        color=color,
        brand=brand,
        rating=rating,
        search=search,
        sort=sort,
        page=page,
        page_size=page_size,
    )
    return ProductService(db).list_products(params)


@router.get("/{product_id}", response_model=ProductRead)
def get_product(product_id: int, db: Session = Depends(get_db)) -> Product:
    return ProductService(db).get_product(product_id)


@router.post("", response_model=ProductRead)
def create_product(
    payload: ProductCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
) -> Product:
    return ProductService(db).create_product(payload)


@router.patch("/{product_id}", response_model=ProductRead)
def update_product(
    product_id: int,
    payload: ProductUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
) -> Product:
    return ProductService(db).update_product(product_id, payload)


@router.get("/admin/low-stock", response_model=list[ProductRead])
def low_stock_products(
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN, UserRole.EMPLOYEE)),
) -> list[Product]:
    stmt = select(Product).where(Product.stock_quantity <= Product.low_stock_threshold).order_by(Product.stock_quantity.asc())
    return list(db.execute(stmt).scalars().all())
