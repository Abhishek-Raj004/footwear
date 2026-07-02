from decimal import Decimal

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.product import Product, ProductImage
from app.repositories.product_repository import ProductRepository
from app.schemas.product import ProductCreate, ProductFilterParams, ProductRead, ProductUpdate
from app.utils.pagination import PaginatedResponse, paginate


class ProductService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = ProductRepository(db)

    def list_products(self, params: ProductFilterParams) -> PaginatedResponse[ProductRead]:
        items = self.repo.list_filtered(
            category_slug=params.category,
            min_price=params.min_price,
            max_price=params.max_price,
            size=params.size,
            color=params.color,
            brand=params.brand,
            rating=params.rating,
            search=params.search,
            sort=params.sort,
        )
        return paginate(items, params.page, params.page_size)

    def get_product(self, product_id: int) -> Product:
        product = self.repo.get(product_id)
        if not product:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
        return product

    def create_product(self, payload: ProductCreate) -> Product:
        product = Product(
            name=payload.name,
            slug=payload.slug,
            description=payload.description,
            sku=payload.sku,
            category_id=payload.category_id,
            brand=payload.brand,
            price=Decimal(str(payload.price)),
            discount_price=Decimal(str(payload.discount_price)) if payload.discount_price else None,
            stock_quantity=payload.stock_quantity,
            low_stock_threshold=payload.low_stock_threshold,
            sizes=payload.sizes,
            colors=payload.colors,
            is_active=payload.is_active,
        )
        self.db.add(product)
        self.db.flush()
        if payload.image_urls:
            for index, image_url in enumerate(payload.image_urls):
                self.db.add(ProductImage(product_id=product.id, image_url=image_url, sort_order=index))
        self.db.commit()
        self.db.refresh(product)
        return self.get_product(product.id)

    def update_product(self, product_id: int, payload: ProductUpdate) -> Product:
        product = self.get_product(product_id)
        data = payload.model_dump(exclude_unset=True)
        image_urls = data.pop("image_urls", None)
        for key, value in data.items():
            if key in {"price", "discount_price"} and value is not None:
                setattr(product, key, Decimal(str(value)))
            else:
                setattr(product, key, value)

        if image_urls is not None:
            for existing in list(product.images):
                self.db.delete(existing)
            self.db.flush()
            for index, image_url in enumerate(image_urls):
                self.db.add(ProductImage(product_id=product.id, image_url=image_url, sort_order=index))

        self.db.commit()
        return self.get_product(product.id)
