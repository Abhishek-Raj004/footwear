from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_active_user
from app.database.session import get_db
from app.models.user import Address, User
from app.schemas.common import MessageResponse
from app.schemas.user import AddressCreate, AddressRead, UserRead, UserUpdate

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/me", response_model=UserRead)
def get_me(current_user: User = Depends(get_current_active_user)) -> User:
    return current_user


@router.patch("/me", response_model=UserRead)
def update_me(
    payload: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> User:
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(current_user, key, value)
    db.commit()
    db.refresh(current_user)
    return current_user


@router.get("/me/addresses", response_model=list[AddressRead])
def list_addresses(db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)) -> list[Address]:
    stmt = select(Address).where(Address.user_id == current_user.id).order_by(Address.created_at.desc())
    return list(db.execute(stmt).scalars().all())


@router.post("/me/addresses", response_model=AddressRead)
def add_address(
    payload: AddressCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Address:
    address = Address(user_id=current_user.id, **payload.model_dump())
    db.add(address)
    db.commit()
    db.refresh(address)
    return address


@router.delete("/me/addresses/{address_id}", response_model=MessageResponse)
def delete_address(address_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)) -> MessageResponse:
    address = db.execute(select(Address).where(Address.id == address_id, Address.user_id == current_user.id)).scalars().first()
    if not address:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Address not found")
    db.delete(address)
    db.commit()
    return MessageResponse(message="Address removed")
