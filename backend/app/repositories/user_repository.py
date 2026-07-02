from sqlalchemy import Select, func, or_, select
from sqlalchemy.orm import Session

from app.models.commerce import Order
from app.models.user import User
from app.repositories.base import BaseRepository
from app.utils.enums import UserRole


class UserRepository(BaseRepository[User]):
    def __init__(self, db: Session):
        super().__init__(User, db)

    def list_customers(self, query: str | None = None) -> list[tuple[User, int, float]]:
        total_spend = func.coalesce(func.sum(Order.total), 0).label("total_spending")
        total_orders = func.count(Order.id).label("total_orders")
        stmt: Select = (
            select(User, total_orders, total_spend)
            .outerjoin(Order, User.id == Order.customer_id)
            .where(User.role == UserRole.CUSTOMER)
            .group_by(User.id)
            .order_by(User.created_at.desc())
        )
        if query:
            like = f"%{query}%"
            stmt = stmt.where(or_(User.email.ilike(like), User.name.ilike(like), User.public_id.ilike(like)))
        return list(self.db.execute(stmt).all())

    def list_employees(self) -> list[User]:
        stmt = select(User).where(User.role == UserRole.EMPLOYEE).order_by(User.created_at.desc())
        return list(self.db.execute(stmt).scalars().all())
