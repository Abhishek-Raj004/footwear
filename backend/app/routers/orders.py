from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_active_user, require_roles
from app.database.session import get_db
from app.models.commerce import Order
from app.models.user import User
from app.repositories.order_repository import OrderRepository
from app.schemas.common import MessageResponse
from app.schemas.commerce import AssignOrderRequest, CheckoutRequest, OrderRead, OrderStatusUpdate
from app.services.commerce_service import CommerceService
from app.utils.enums import OrderStatus, UserRole

router = APIRouter(prefix="/orders", tags=["Orders"])


@router.post("/checkout", response_model=OrderRead)
def checkout(
    payload: CheckoutRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.CUSTOMER)),
) -> OrderRead:
    return CommerceService(db).checkout(current_user, payload)


@router.get("", response_model=list[OrderRead])
def list_orders(
    order_id: str | None = Query(default=None),
    customer_id: str | None = Query(default=None),
    email: str | None = Query(default=None),
    status_filter: str | None = Query(default=None),
    date_from: datetime | None = Query(default=None),
    date_to: datetime | None = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> list:
    service = CommerceService(db)
    if current_user.role == UserRole.CUSTOMER:
        return service.list_orders_for_user(current_user)
    return OrderRepository(db).search(order_id, customer_id, email, status_filter, date_from, date_to)


@router.get("/{order_id}", response_model=OrderRead)
def get_order(order_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    order = OrderRepository(db).get(order_id)
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    if current_user.role == UserRole.CUSTOMER and order.customer_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cannot access this order")
    return order


@router.patch("/{order_id}/status", response_model=OrderRead)
def update_order_status(
    order_id: int,
    payload: OrderStatusUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN, UserRole.EMPLOYEE)),
) -> OrderRead:
    try:
        new_status = OrderStatus(payload.status)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid order status") from exc
    return CommerceService(db).update_order_status(order_id, new_status)


@router.patch("/{order_id}/assign", response_model=OrderRead)
def assign_order(
    order_id: int,
    payload: AssignOrderRequest,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
) -> OrderRead:
    return CommerceService(db).assign_order(order_id, payload.employee_id)


@router.post("/{order_id}/shipment", response_model=MessageResponse)
def add_shipment(
    order_id: int,
    carrier: str,
    tracking_number: str,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN, UserRole.EMPLOYEE)),
) -> MessageResponse:
    CommerceService(db).add_shipment(order_id, carrier, tracking_number)
    return MessageResponse(message="Shipment updated")


@router.post("/{order_id}/invoice", response_model=MessageResponse)
def generate_invoice(
    order_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN, UserRole.EMPLOYEE)),
) -> MessageResponse:
    order = OrderRepository(db).get(order_id)
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    order.invoice_url = f"/api/v1/orders/{order_id}/invoice.pdf"
    db.commit()
    return MessageResponse(message="Invoice generated")


@router.get("/track/{order_number}")
def track_order(order_number: str, db: Session = Depends(get_db), _: User = Depends(get_current_active_user)) -> dict:
    order = db.query(Order).filter_by(order_number=order_number).first()
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    shipment = order.shipment
    return {
        "order_number": order.order_number,
        "status": order.status,
        "payment_status": order.payment_status,
        "shipment": {
            "carrier": shipment.carrier if shipment else None,
            "tracking_number": shipment.tracking_number if shipment else None,
            "status": shipment.status if shipment else "Processing",
            "eta": shipment.eta if shipment else None,
        },
    }
