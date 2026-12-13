import logging

import httpx
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.core.config import settings
from app.core.database import SessionLocal
from app.models.appointment import Appointment, CancelledBy
from app.models.provider import ServiceProvider
from app.notifications.messages import (
    format_cancelled_appointment,
    format_confirmed_appointment,
    format_new_appointment,
)

logger = logging.getLogger(__name__)


def send_telegram_message(chat_id: int, text: str) -> bool:
    """Telegram Bot API orqali xabar yuboradi; xatolik bo'lsa loglaydi va ilovani buzmaydi."""
    if not settings.TELEGRAM_BOT_TOKEN:
        logger.warning("TELEGRAM_BOT_TOKEN sozlanmagan, xabar yuborilmadi.")
        return False

    url = f"https://api.telegram.org/bot{settings.TELEGRAM_BOT_TOKEN}/sendMessage"
    try:
        with httpx.Client(timeout=10.0) as client:
            response = client.post(url, json={"chat_id": chat_id, "text": text})
            response.raise_for_status()
        return True
    except Exception:
        logger.exception("Telegram xabarini yuborishda xatolik (chat_id=%s)", chat_id)
        return False


def _load_appointment_for_notification(db: Session, appointment_id: int) -> Appointment | None:
    """Xabarnoma uchun navbat va bog'langan foydalanuvchilarni yuklaydi."""
    return db.scalar(
        select(Appointment)
        .options(
            joinedload(Appointment.time_slot),
            joinedload(Appointment.client),
            joinedload(Appointment.provider).joinedload(ServiceProvider.user),
        )
        .where(Appointment.id == appointment_id),
    )


def notify_new_appointment(appointment_id: int) -> None:
    """T1: Yangi navbat yaratilganda provider'ga Telegram xabar yuboradi."""
    db = SessionLocal()
    try:
        appointment = _load_appointment_for_notification(db, appointment_id)
        if appointment is None:
            return
        chat_id = appointment.provider.user.telegram_chat_id
        if chat_id is not None:
            send_telegram_message(chat_id, format_new_appointment(appointment))
    except Exception:
        logger.exception("notify_new_appointment xatosi (appointment_id=%s)", appointment_id)
    finally:
        db.close()


def notify_appointment_confirmed(appointment_id: int) -> None:
    """T2: Navbat tasdiqlanganda mijozga Telegram xabar yuboradi."""
    db = SessionLocal()
    try:
        appointment = _load_appointment_for_notification(db, appointment_id)
        if appointment is None:
            return
        chat_id = appointment.client.telegram_chat_id
        if chat_id is not None:
            send_telegram_message(chat_id, format_confirmed_appointment(appointment))
    except Exception:
        logger.exception("notify_appointment_confirmed xatosi (appointment_id=%s)", appointment_id)
    finally:
        db.close()


def notify_appointment_cancelled(appointment_id: int) -> None:
    """T3: Navbat bekor qilinganda qarshi tomonga Telegram xabar yuboradi."""
    db = SessionLocal()
    try:
        appointment = _load_appointment_for_notification(db, appointment_id)
        if appointment is None:
            return
        if appointment.cancelled_by == CancelledBy.CLIENT:
            chat_id = appointment.provider.user.telegram_chat_id
        else:
            chat_id = appointment.client.telegram_chat_id
        if chat_id is not None:
            send_telegram_message(chat_id, format_cancelled_appointment(appointment))
    except Exception:
        logger.exception("notify_appointment_cancelled xatosi (appointment_id=%s)", appointment_id)
    finally:
        db.close()
