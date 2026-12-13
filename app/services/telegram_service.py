import secrets

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import BusinessError
from app.models.user import User


def create_telegram_link(db: Session, user: User) -> str:
    """Foydalanuvchi uchun Telegram bog'lash tokeni va havolasini yaratadi."""
    token = secrets.token_urlsafe(16)
    user.telegram_link_token = token
    db.commit()
    return f"https://t.me/{settings.TELEGRAM_BOT_USERNAME}?start={token}"


def confirm_telegram_link(db: Session, token: str, chat_id: int) -> User:
    """Bot yuborgan token va chat_id asosida Telegram hisobini bog'laydi."""
    user = db.scalar(select(User).where(User.telegram_link_token == token))
    if user is None:
        raise BusinessError(
            code="invalid_link_token",
            message="Bog'lash tokeni topilmadi yoki eskirgan.",
            status_code=404,
        )

    existing_owner = db.scalar(
        select(User).where(
            User.telegram_chat_id == chat_id,
            User.id != user.id,
        ),
    )
    if existing_owner is not None:
        raise BusinessError(
            code="telegram_already_linked",
            message="Bu Telegram hisobi boshqa foydalanuvchiga bog'langan.",
            status_code=409,
        )

    user.telegram_chat_id = chat_id
    user.telegram_link_token = None
    db.commit()
    db.refresh(user)
    return user
