from sqlalchemy import Select, and_, desc, or_, select
from sqlalchemy.orm import Session, joinedload

from app.models.product import Product


class ProductRepository:
    def __init__(self, db: Session):
        self.db = db

    def get(self, product_id: int) -> Product | None:
        stmt = select(Product).options(joinedload(Product.images)).where(Product.id == product_id)
        return self.db.execute(stmt).unique().scalars().first()

    def list_filtered(
        self,
        category_slug: str | None = None,
        min_price: float | None = None,
        max_price: float | None = None,
        size: str | None = None,
        color: str | None = None,
        brand: str | None = None,
        rating: float | None = None,
        search: str | None = None,
        sort: str = "newest",
    ) -> list[Product]:
        stmt: Select = select(Product).options(joinedload(Product.images), joinedload(Product.category)).where(Product.is_active.is_(True))
        conditions = []
        if category_slug:
            conditions.append(Product.category.has(slug=category_slug))
        if min_price is not None:
            conditions.append(Product.price >= min_price)
        if max_price is not None:
            conditions.append(Product.price <= max_price)
        if size:
            conditions.append(Product.sizes.contains([size]))
        if color:
            conditions.append(Product.colors.contains([color]))
        if brand:
            conditions.append(Product.brand.ilike(brand))
        if rating is not None:
            conditions.append(Product.rating_avg >= rating)
        if search:
            like = f"%{search}%"
            conditions.append(or_(Product.name.ilike(like), Product.description.ilike(like), Product.sku.ilike(like)))
        if conditions:
            stmt = stmt.where(and_(*conditions))

        if sort == "price_asc":
            stmt = stmt.order_by(Product.price.asc())
        elif sort == "price_desc":
            stmt = stmt.order_by(Product.price.desc())
        elif sort == "best_selling":
            stmt = stmt.order_by(Product.sold_count.desc())
        else:
            stmt = stmt.order_by(desc(Product.created_at))

        return list(self.db.execute(stmt).unique().scalars().all())
