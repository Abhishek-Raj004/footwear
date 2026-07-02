from datetime import datetime

from sqlalchemy import Select, and_, or_, select
from sqlalchemy.orm import Session, joinedload

from app.models.commerce import Order


class OrderRepository:
    def __init__(self, db: Session):
        self.db = db

    def get(self, order_id: int) -> Order | None:
        stmt = (
            select(Order)
            .options(joinedload(Order.items), joinedload(Order.shipment), joinedload(Order.customer))
            .where(Order.id == order_id)
        )
        return self.db.execute(stmt).unique().scalars().first()

    def list_for_customer(self, customer_id: int) -> list[Order]:
        stmt = (
            select(Order)
            .options(joinedload(Order.items), joinedload(Order.shipment))
            .where(Order.customer_id == customer_id)
            .order_by(Order.created_at.desc())
        )
        return list(self.db.execute(stmt).unique().scalars().all())

    def search(
        self,
        order_id: str | None = None,
        customer_id: str | None = None,
        email: str | None = None,
        status: str | None = None,
        date_from: datetime | None = None,
        date_to: datetime | None = None,
    ) -> list[Order]:
        stmt: Select = select(Order).options(joinedload(Order.customer), joinedload(Order.items)).order_by(Order.created_at.desc())
        filters = []
        if order_id:
            like = f"%{order_id}%"
            filters.append(or_(Order.order_number.ilike(like), Order.public_id.ilike(like)))
        if customer_id:
            filters.append(Order.customer.has(public_id=customer_id))
        if email:
            filters.append(Order.customer.has(email=email))
        if status:
            filters.append(Order.status == status)
        if date_from:
            filters.append(Order.created_at >= date_from)
        if date_to:
            filters.append(Order.created_at <= date_to)
        if filters:
            stmt = stmt.where(and_(*filters))
        return list(self.db.execute(stmt).unique().scalars().all())
