from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_active_user, require_roles
from app.database.session import get_db
from app.models.user import User
from app.repositories.order_repository import OrderRepository
from app.schemas.common import MessageResponse
from app.schemas.commerce import PaymentIntentRequest, PaymentWebhookPayload
from app.services.payment_service import PaymentService
from app.utils.enums import UserRole

router = APIRouter(prefix="/payments", tags=["Payments"])


@router.post("/intent")
def create_payment_intent(
    payload: PaymentIntentRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> dict:
    order = OrderRepository(db).get(payload.order_id)
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    if current_user.role == UserRole.CUSTOMER and order.customer_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not allowed")
    return PaymentService(db).create_payment(order, payload.provider)


@router.post("/webhook", response_model=MessageResponse)
def payment_webhook(payload: PaymentWebhookPayload, db: Session = Depends(get_db)) -> MessageResponse:
    PaymentService(db).verify_webhook(payload.provider, payload.payload, payload.signature)
    return MessageResponse(message="Webhook accepted")
