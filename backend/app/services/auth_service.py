import secrets
from datetime import UTC, datetime

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import create_token, decode_token, hash_password, verify_password
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import LoginRequest, RegisterRequest
from app.services.email_service import EmailService
from app.utils.enums import UserRole


class AuthService:
    def __init__(self, db: Session):
        self.db = db
        self.settings = get_settings()
        self.users = UserRepository(db)
        self.email_service = EmailService()

    def _token_pair(self, user: User) -> dict:
        access_token = create_token(
            subject=str(user.id),
            token_type="access",
            expires_delta_minutes=self.settings.access_token_expire_minutes,
            extra={"role": user.role.value},
        )
        refresh_token = create_token(
            subject=str(user.id),
            token_type="refresh",
            expires_delta_minutes=self.settings.refresh_token_expire_minutes,
            extra={"role": user.role.value},
        )
        return {"access_token": access_token, "refresh_token": refresh_token}

    def register_customer(self, payload: RegisterRequest) -> User:
        existing = self.users.get_by(email=payload.email.lower().strip())
        if existing:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email is already registered")
        user = self.users.create(
            name=payload.name.strip(),
            email=payload.email.lower().strip(),
            phone=payload.phone,
            hashed_password=hash_password(payload.password),
            role=UserRole.CUSTOMER,
            is_active=False,
            is_verified=False,
            is_blocked=False,
        )
        token = create_token(
            subject=str(user.id),
            token_type="verify",
            expires_delta_minutes=self.settings.verify_token_expire_minutes,
            extra={"email": user.email},
        )
        verification_url = f"{self.settings.frontend_url}/verify-email?token={token}"
        self.email_service.send_verification_email(user.email, verification_url)
        self.db.commit()
        self.db.refresh(user)
        return user

    def verify_email(self, token: str) -> User:
        try:
            payload = decode_token(token)
        except ValueError as exc:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid verification token") from exc
        if payload.get("type") != "verify":
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid verification token")
        user_id = payload.get("sub")
        user = self.users.get(int(user_id)) if user_id else None
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
        user.is_verified = True
        user.is_active = True
        self.db.commit()
        self.db.refresh(user)
        return user

    def login(self, payload: LoginRequest) -> tuple[User, dict]:
        user = self.users.get_by(email=payload.email.lower().strip())
        if not user or not verify_password(payload.password, user.hashed_password):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")
        if not user.is_verified:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Please verify your email first")
        if not user.is_active:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account is not active")
        if user.is_blocked:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User is blocked")
        user.last_login_at = datetime.now(UTC)
        tokens = self._token_pair(user)
        self.db.commit()
        return user, tokens

    def refresh_tokens(self, refresh_token: str) -> dict:
        try:
            payload = decode_token(refresh_token)
        except ValueError as exc:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token") from exc
        if payload.get("type") != "refresh":
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")
        user_id = payload.get("sub")
        user = self.users.get(int(user_id)) if user_id else None
        if not user or not user.is_active or user.is_blocked:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User is not eligible for refresh")
        return self._token_pair(user)

    def request_password_reset(self, email: str) -> None:
        user = self.users.get_by(email=email.lower().strip())
        if not user:
            return
        token = create_token(
            subject=str(user.id),
            token_type="reset",
            expires_delta_minutes=self.settings.reset_token_expire_minutes,
            extra={"email": user.email},
        )
        reset_url = f"{self.settings.frontend_url}/reset-password?token={token}"
        self.email_service.send_password_reset_email(user.email, reset_url)

    def reset_password(self, token: str, new_password: str) -> None:
        try:
            payload = decode_token(token)
        except ValueError as exc:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid reset token") from exc
        token_type = payload.get("type")
        if token_type not in {"reset", "employee_activation"}:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid reset token")
        user_id = payload.get("sub")
        user = self.users.get(int(user_id)) if user_id else None
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
        user.hashed_password = hash_password(new_password)
        if token_type == "employee_activation":
            user.is_active = True
            user.is_verified = True
        self.db.commit()

    def create_employee(self, name: str, email: str, phone: str | None = None) -> User:
        existing = self.users.get_by(email=email.lower().strip())
        if existing:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already exists")
        employee_code = f"EMP-{secrets.randbelow(89999) + 10000}"
        temp_password = secrets.token_urlsafe(12)
        user = self.users.create(
            name=name.strip(),
            email=email.lower().strip(),
            phone=phone,
            hashed_password=hash_password(temp_password),
            role=UserRole.EMPLOYEE,
            employee_id=employee_code,
            is_active=False,
            is_verified=False,
            is_blocked=False,
        )
        token = create_token(
            subject=str(user.id),
            token_type="employee_activation",
            expires_delta_minutes=self.settings.verify_token_expire_minutes,
            extra={"email": user.email},
        )
        activation_url = f"{self.settings.frontend_url}/activate-employee?token={token}"
        self.email_service.send_employee_activation_email(user.email, activation_url)
        self.db.commit()
        self.db.refresh(user)
        return user
