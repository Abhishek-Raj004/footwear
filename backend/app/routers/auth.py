from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.rate_limit import rate_limit_dependency
from app.core.security import decode_token
from app.database.session import get_db
from app.schemas.auth import (
    AuthPayload,
    ForgotPasswordRequest,
    LoginRequest,
    RefreshRequest,
    RegisterRequest,
    ResetPasswordRequest,
    VerifyEmailRequest,
)
from app.schemas.common import MessageResponse
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=MessageResponse, dependencies=[Depends(rate_limit_dependency)])
def register_customer(payload: RegisterRequest, db: Session = Depends(get_db)) -> MessageResponse:
    service = AuthService(db)
    service.register_customer(payload)
    return MessageResponse(message="Registration successful. Please verify your email.")


@router.post("/verify-email", response_model=MessageResponse)
def verify_email(payload: VerifyEmailRequest, db: Session = Depends(get_db)) -> MessageResponse:
    service = AuthService(db)
    service.verify_email(payload.token)
    return MessageResponse(message="Email verified successfully. You can now login.")


@router.post("/login", response_model=AuthPayload, dependencies=[Depends(rate_limit_dependency)])
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> AuthPayload:
    service = AuthService(db)
    user, tokens = service.login(payload)
    return AuthPayload(user=user, **tokens)


@router.post("/refresh-token", response_model=AuthPayload)
def refresh_tokens(payload: RefreshRequest, db: Session = Depends(get_db)) -> AuthPayload:
    service = AuthService(db)
    tokens = service.refresh_tokens(payload.refresh_token)
    token_payload = decode_token(tokens["access_token"])
    user_id = int(token_payload["sub"])
    user = service.users.get(user_id)
    return AuthPayload(user=user, **tokens)  # type: ignore[arg-type]


@router.post("/forgot-password", response_model=MessageResponse, dependencies=[Depends(rate_limit_dependency)])
def forgot_password(payload: ForgotPasswordRequest, db: Session = Depends(get_db)) -> MessageResponse:
    service = AuthService(db)
    service.request_password_reset(payload.email)
    return MessageResponse(message="If the email exists, a password reset link has been sent.")


@router.post("/reset-password", response_model=MessageResponse)
def reset_password(payload: ResetPasswordRequest, db: Session = Depends(get_db)) -> MessageResponse:
    service = AuthService(db)
    service.reset_password(payload.token, payload.new_password)
    return MessageResponse(message="Password updated successfully.")


@router.post("/activate-employee", response_model=MessageResponse)
def activate_employee(payload: ResetPasswordRequest, db: Session = Depends(get_db)) -> MessageResponse:
    service = AuthService(db)
    service.reset_password(payload.token, payload.new_password)
    return MessageResponse(message="Employee account activated.")
