from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth.dependencies import require_roles
from app.database.session import get_db
from app.models.commerce import Coupon
from app.models.user import User
from app.schemas.commerce import CouponCreate, CouponRead
from app.schemas.common import MessageResponse
from app.utils.enums import CouponType, UserRole

router = APIRouter(prefix="/coupons", tags=["Coupons"])


@router.get("", response_model=list[CouponRead])
def list_coupons(
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
) -> list[Coupon]:
    return list(db.execute(select(Coupon).order_by(Coupon.created_at.desc())).scalars().all())


@router.post("", response_model=CouponRead)
def create_coupon(
    payload: CouponCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
) -> Coupon:
    if payload.coupon_type not in {CouponType.PERCENTAGE.value, CouponType.FIXED.value}:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid coupon type")
    coupon = Coupon(
        code=payload.code.upper(),
        coupon_type=CouponType(payload.coupon_type),
        value=payload.value,
        min_order_value=payload.min_order_value,
        usage_limit=payload.usage_limit,
        expires_at=payload.expires_at,
        is_active=payload.is_active,
    )
    db.add(coupon)
    db.commit()
    db.refresh(coupon)
    return coupon


@router.patch("/{coupon_id}/toggle", response_model=MessageResponse)
def toggle_coupon(
    coupon_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
) -> MessageResponse:
    coupon = db.get(Coupon, coupon_id)
    if not coupon:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Coupon not found")
    coupon.is_active = not coupon.is_active
    db.commit()
    return MessageResponse(message=f"Coupon {'activated' if coupon.is_active else 'deactivated'}")
