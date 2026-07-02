from fastapi import APIRouter, Depends, HTTPException, status as http_status
from sqlalchemy.orm import Session

from app.auth.dependencies import require_roles
from app.database.session import get_db
from app.models.user import User
from app.repositories.order_repository import OrderRepository
from app.schemas.analytics import EmployeeAnalytics
from app.schemas.common import MessageResponse
from app.services.analytics_service import AnalyticsService
from app.services.commerce_service import CommerceService
from app.utils.enums import OrderStatus, UserRole

router = APIRouter(prefix="/employee", tags=["Employee"])


@router.get("/analytics", response_model=EmployeeAnalytics)
def employee_analytics(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.EMPLOYEE, UserRole.ADMIN)),
) -> EmployeeAnalytics:
    return AnalyticsService(db).employee_snapshot(current_user.id)


@router.get("/orders")
def employee_orders(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.EMPLOYEE, UserRole.ADMIN)),
) -> list:
    return [order for order in OrderRepository(db).search() if order.assigned_employee_id == current_user.id]


@router.patch("/orders/{order_id}/status", response_model=MessageResponse)
def employee_update_order_status(
    order_id: int,
    order_status_text: str,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.EMPLOYEE, UserRole.ADMIN)),
) -> MessageResponse:
    try:
        order_status = OrderStatus(order_status_text)
    except ValueError as exc:
        raise HTTPException(status_code=http_status.HTTP_400_BAD_REQUEST, detail="Invalid order status") from exc
    CommerceService(db).update_order_status(order_id, order_status)
    return MessageResponse(message="Order status updated")


@router.post("/orders/{order_id}/shipment", response_model=MessageResponse)
def employee_add_shipment(
    order_id: int,
    carrier: str,
    tracking_number: str,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.EMPLOYEE, UserRole.ADMIN)),
) -> MessageResponse:
    CommerceService(db).add_shipment(order_id, carrier, tracking_number)
    return MessageResponse(message="Shipment information added")
