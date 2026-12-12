import jwt
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import BusinessError
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.models.user import User
from app.schemas.auth import TokenResponse
from app.schemas.user import UserCreate, UserUpdate


def _issue_tokens(user: User) -> TokenResponse:
    """Foydalanuvchi uchun access va refresh token juftligini yaratadi."""
    access_token = create_access_token(
        subject=user.id,
        extra_claims={"role": user.role.value},
    )
    refresh_token = create_refresh_token(subject=user.id)
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
    )


def register_user(db: Session, data: UserCreate) -> User:
    """Yangi foydalanuvchini ro'yxatdan o'tkazadi."""
    normalized_email = data.email.strip().lower()
    existing = db.scalar(select(User).where(User.email == normalized_email))
    if existing is not None:
        raise BusinessError(
            code="email_exists",
            message="Bu email bilan foydalanuvchi allaqachon mavjud.",
            status_code=409,
        )

    user = User(
        email=normalized_email,
        hashed_password=hash_password(data.password),
        full_name=data.full_name,
        phone_number=data.phone_number,
        role=data.role,
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise BusinessError(
            code="email_exists",
            message="Bu email bilan foydalanuvchi allaqachon mavjud.",
            status_code=409,
        )
    db.refresh(user)
    return user


def authenticate_user(db: Session, email: str, password: str) -> TokenResponse:
    """Email va parol orqali foydalanuvchini autentifikatsiya qiladi."""
    normalized_email = email.strip().lower()
    user = db.scalar(select(User).where(User.email == normalized_email))
    if user is None or not verify_password(password, user.hashed_password):
        raise BusinessError(
            code="invalid_credentials",
            message="Email yoki parol noto'g'ri.",
            status_code=401,
        )
    if not user.is_active:
        raise BusinessError(
            code="user_inactive",
            message="Foydalanuvchi hisobi faol emas.",
            status_code=403,
        )
    return _issue_tokens(user)


def refresh_user_tokens(db: Session, refresh_token: str) -> TokenResponse:
    """Refresh token yordamida yangi tokenlar beradi."""
    try:
        payload = decode_token(refresh_token, expected_type="refresh")
        user_id = int(payload["sub"])
    except (jwt.InvalidTokenError, ValueError, TypeError):
        raise BusinessError(
            code="invalid_token",
            message="Refresh token yaroqsiz yoki muddati o'tgan.",
            status_code=401,
        )

    user = db.get(User, user_id)
    if user is None or not user.is_active:
        raise BusinessError(
            code="invalid_token",
            message="Foydalanuvchi topilmadi yoki faol emas.",
            status_code=401,
        )
    return _issue_tokens(user)


def update_current_user(db: Session, user: User, data: UserUpdate) -> User:
    """Joriy foydalanuvchining ruxsat etilgan profil maydonlarini yangilaydi."""
    updates = data.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(user, field, value)
    db.commit()
    db.refresh(user)
    return user
