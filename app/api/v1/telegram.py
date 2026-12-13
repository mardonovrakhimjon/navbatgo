import secrets
from typing import Annotated

from fastapi import APIRouter, Header, HTTPException, status

from app.api.deps import CurrentUser, DbSession
from app.core.config import settings
from app.schemas.common import ErrorResponse
from app.schemas.telegram import (
    TelegramConfirmRequest,
    TelegramConfirmResponse,
    TelegramLinkResponse,
)
from app.services import telegram_service

router = APIRouter(prefix="/telegram", tags=["Telegram"])


@router.post(
    "/link",
    response_model=TelegramLinkResponse,
    summary="Telegram hisobini bog'lash havolasini olish",
)
def link_telegram(
    current_user: CurrentUser,
    db: DbSession,
) -> TelegramLinkResponse:
    """Joriy foydalanuvchi uchun bir martalik Telegram bog'lash havolasini yaratadi."""
    link = telegram_service.create_telegram_link(db, current_user)
    return TelegramLinkResponse(link=link)


@router.post(
    "/confirm",
    response_model=TelegramConfirmResponse,
    summary="Bot orqali Telegram hisobini bog'lashni tasdiqlash",
    responses={
        401: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
        409: {"model": ErrorResponse},
    },
)
def confirm_telegram(
    data: TelegramConfirmRequest,
    db: DbSession,
    x_bot_secret: Annotated[str | None, Header(alias="X-Bot-Secret")] = None,
) -> TelegramConfirmResponse:
    """Faqat Telegram bot (`X-Bot-Secret`) chaqiradigan bog'lashni tasdiqlash endpointi."""
    if (
        not settings.BOT_API_SECRET
        or not x_bot_secret
        or not secrets.compare_digest(x_bot_secret, settings.BOT_API_SECRET)
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Bot maxfiy kaliti noto'g'ri.",
        )

    telegram_service.confirm_telegram_link(db, data.token, data.chat_id)
    return TelegramConfirmResponse(
        status="ok",
        message="Telegram hisobingiz muvaffaqiyatli bog'landi.",
    )
