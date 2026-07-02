from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.auth.dependencies import require_roles
from app.database.session import get_db
from app.models.user import User
from app.schemas.common import MessageResponse
from app.schemas.commerce import CartItemCreate, CartItemUpdate, CartSummary
from app.services.commerce_service import CommerceService
from app.utils.enums import UserRole

router = APIRouter(prefix="/cart", tags=["Cart"])


@router.get("", response_model=CartSummary)
def get_cart(
    coupon_code: str | None = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.CUSTOMER)),
) -> CartSummary:
    return CommerceService(db).cart_summary(current_user.id, coupon_code)


@router.post("", response_model=MessageResponse)
def add_cart_item(
    payload: CartItemCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.CUSTOMER)),
) -> MessageResponse:
    CommerceService(db).add_to_cart(
        current_user.id,
        payload.product_id,
        quantity=payload.quantity,
        selected_size=payload.selected_size,
        selected_color=payload.selected_color,
    )
    return MessageResponse(message="Item added to cart")


@router.patch("/{cart_item_id}", response_model=MessageResponse)
def update_cart_item(
    cart_item_id: int,
    payload: CartItemUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.CUSTOMER)),
) -> MessageResponse:
    CommerceService(db).update_cart_item(current_user.id, cart_item_id, payload.quantity)
    return MessageResponse(message="Cart item updated")


@router.delete("/{cart_item_id}", response_model=MessageResponse)
def remove_cart_item(
    cart_item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.CUSTOMER)),
) -> MessageResponse:
    CommerceService(db).remove_cart_item(current_user.id, cart_item_id)
    return MessageResponse(message="Cart item removed")
