from collections.abc import Callable
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.exceptions import BusinessError
from app.core.security import decode_token
from app.models.provider import ServiceProvider
from app.models.user import User, UserRole

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")
DbSession = Annotated[Session, Depends(get_db)]


def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    db: DbSession,
) -> User:
    """Bearer access tokenni tekshiradi va joriy foydalanuvchini qaytaradi."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Token yaroqsiz yoki muddati o'tgan.",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = decode_token(token, expected_type="access")
        user_id = int(payload["sub"])
    except (jwt.InvalidTokenError, ValueError, TypeError):
        raise credentials_exception

    user = db.get(User, user_id)
    if user is None or not user.is_active:
        raise credentials_exception
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


def require_role(*roles: UserRole) -> Callable[[User], User]:
    """Foydalanuvchi roli ruxsat etilgan rollardan biri ekanligini tekshiruvchi dependency."""

    def checker(user: CurrentUser) -> User:
        if user.role not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Bu amal uchun ruxsat yo'q.",
            )
        return user

    return checker


ProviderUser = Annotated[User, Depends(require_role(UserRole.PROVIDER))]
ClientUser = Annotated[User, Depends(require_role(UserRole.CLIENT))]


def get_current_provider(
    user: ProviderUser,
    db: DbSession,
) -> ServiceProvider:
    """Joriy provider profilini qaytaradi. Profil bo'lmasa 400 profile_required tashlaydi."""
    provider = db.scalar(select(ServiceProvider).where(ServiceProvider.user_id == user.id))
    if provider is None:
        raise BusinessError(
            code="profile_required",
            message="Avval provider profilini yarating.",
            status_code=400,
        )
    return provider


CurrentProvider = Annotated[ServiceProvider, Depends(get_current_provider)]
