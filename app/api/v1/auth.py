from typing import Annotated

from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm

from app.api.deps import CurrentUser, DbSession
from app.models.user import User
from app.schemas.auth import RefreshRequest, TokenResponse
from app.schemas.common import ErrorResponse
from app.schemas.user import UserCreate, UserRead, UserUpdate
from app.services import auth_service

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post(
    "/register",
    response_model=UserRead,
    status_code=status.HTTP_201_CREATED,
    summary="Ro'yxatdan o'tish",
    responses={409: {"model": ErrorResponse}},
)
def register(
    data: UserCreate,
    db: DbSession,
) -> User:
    """Yangi `client` yoki `provider` hisobini yaratadi."""
    return auth_service.register_user(db, data)


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Tizimga kirish (JWT)",
    responses={401: {"model": ErrorResponse}, 403: {"model": ErrorResponse}},
)
def login(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: DbSession,
) -> TokenResponse:
    """Email (`username`) va parol orqali `access_token` hamda `refresh_token` qaytaradi."""
    return auth_service.authenticate_user(db, form_data.username, form_data.password)


@router.post(
    "/refresh",
    response_model=TokenResponse,
    summary="Access tokenni yangilash",
    responses={401: {"model": ErrorResponse}},
)
def refresh(
    data: RefreshRequest,
    db: DbSession,
) -> TokenResponse:
    """Yaroqli `refresh_token` orqali yangi tokenlar juftligini qaytaradi."""
    return auth_service.refresh_user_tokens(db, data.refresh_token)


@router.get(
    "/me",
    response_model=UserRead,
    summary="Joriy foydalanuvchi profili",
)
def get_me(
    current_user: CurrentUser,
) -> User:
    """Login qilgan foydalanuvchining o'z profil ma'lumotlarini qaytaradi."""
    return current_user


@router.patch(
    "/me",
    response_model=UserRead,
    summary="Profilni tahrirlash",
)
def update_me(
    data: UserUpdate,
    current_user: CurrentUser,
    db: DbSession,
) -> User:
    """Joriy foydalanuvchining ism va telefon raqamini yangilaydi."""
    return auth_service.update_current_user(db, current_user, data)
