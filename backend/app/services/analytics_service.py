from datetime import UTC, datetime
from decimal import Decimal

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.commerce import ContactMessage, Order, OrderItem
from app.models.product import Product
from app.models.user import User
from app.schemas.analytics import AdminAnalytics, EmployeeAnalytics
from app.utils.enums import OrderStatus, PaymentStatus, UserRole


class AnalyticsService:
    def __init__(self, db: Session):
        self.db = db

    def admin_snapshot(self) -> AdminAnalytics:
        revenue = self.db.query(func.coalesce(func.sum(Order.total), 0)).filter(Order.payment_status == PaymentStatus.PAID).scalar()
        total_orders = self.db.query(func.count(Order.id)).scalar() or 0
        pending_orders = self.db.query(func.count(Order.id)).filter(Order.status == OrderStatus.PENDING).scalar() or 0
        low_stock = self.db.query(func.count(Product.id)).filter(Product.stock_quantity <= Product.low_stock_threshold).scalar() or 0
        customers = self.db.query(func.count(User.id)).filter(User.role == UserRole.CUSTOMER).scalar() or 0

        best_sellers_rows = (
            self.db.query(Product.name, func.coalesce(func.sum(OrderItem.quantity), 0).label("units"))
            .join(OrderItem, OrderItem.product_id == Product.id)
            .group_by(Product.name)
            .order_by(func.coalesce(func.sum(OrderItem.quantity), 0).desc())
            .limit(5)
            .all()
        )
        best_sellers = [{"product": row[0], "units": int(row[1])} for row in best_sellers_rows]
        return AdminAnalytics(
            total_revenue=float((revenue if isinstance(revenue, Decimal) else Decimal(str(revenue))).quantize(Decimal("0.01"))),
            total_orders=total_orders,
            pending_orders=pending_orders,
            low_stock_products=low_stock,
            total_customers=customers,
            best_selling_products=best_sellers,
        )

    def employee_snapshot(self, employee_id: int) -> EmployeeAnalytics:
        assigned_orders = self.db.query(func.count(Order.id)).filter(Order.assigned_employee_id == employee_id).scalar() or 0
        today = datetime.now(UTC).date()
        shipped_today = (
            self.db.query(func.count(Order.id))
            .filter(Order.assigned_employee_id == employee_id, Order.status == OrderStatus.SHIPPED, func.date(Order.updated_at) == today)
            .scalar()
            or 0
        )
        pending_queries = self.db.query(func.count(ContactMessage.id)).filter(ContactMessage.is_resolved.is_(False)).scalar() or 0
        return EmployeeAnalytics(
            assigned_orders=assigned_orders,
            shipped_today=shipped_today,
            pending_queries=pending_queries,
        )
