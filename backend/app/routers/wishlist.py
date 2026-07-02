from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.auth.dependencies import require_roles
from app.database.session import get_db
from app.models.user import User
from app.schemas.common import MessageResponse
from app.schemas.commerce import WishlistAction
from app.utils.enums import UserRole
from app.services.commerce_service import CommerceService

router = APIRouter(prefix="/wishlist", tags=["Wishlist"])


@router.get("")
def get_wishlist(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.CUSTOMER)),
) -> list[dict]:
    items = CommerceService(db).wishlist_items(current_user.id)
    payload = []
    for item in items:
        payload.append(
            {
                "id": item.id,
                "product_id": item.product_id,
                "name": item.product.name,
                "slug": item.product.slug,
                "price": float(item.product.effective_price),
                "image_url": item.product.images[0].image_url if item.product.images else None,
                "stock_quantity": item.product.stock_quantity,
            }
        )
    return payload


@router.post("", response_model=MessageResponse)
def add_to_wishlist(
    payload: WishlistAction,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.CUSTOMER)),
) -> MessageResponse:
    CommerceService(db).add_to_wishlist(current_user.id, payload.product_id)
    return MessageResponse(message="Item added to wishlist")


@router.delete("/{product_id}", response_model=MessageResponse)
def remove_from_wishlist(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.CUSTOMER)),
) -> MessageResponse:
    CommerceService(db).remove_from_wishlist(current_user.id, product_id)
    return MessageResponse(message="Item removed from wishlist")


@router.post("/{product_id}/move-to-cart", response_model=MessageResponse)
def move_wishlist_item_to_cart(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.CUSTOMER)),
) -> MessageResponse:
    service = CommerceService(db)
    service.add_to_cart(current_user.id, product_id, quantity=1)
    service.remove_from_wishlist(current_user.id, product_id)
    return MessageResponse(message="Item moved to cart")
