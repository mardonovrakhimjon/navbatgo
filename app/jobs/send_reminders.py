import logging
from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.core.config import settings
from app.core.database import SessionLocal
from app.models.appointment import Appointment, AppointmentStatus
from app.models.time_slot import TimeSlot
from app.notifications.messages import format_appointment_reminder
from app.notifications.telegram import send_telegram_message

logger = logging.getLogger(__name__)


def send_due_reminders(db: Session | None = None) -> int:
    """Tasdiqlangan va yaqinlashayotgan navbatlar uchun eslatmalarni yuboradi."""
    owns_session = db is None
    session = SessionLocal() if db is None else db
    sent_count = 0
    try:
        now_utc = datetime.now(UTC)
        window_end = now_utc + timedelta(minutes=settings.REMINDER_MINUTES_BEFORE)

        appointments = list(
            session.scalars(
                select(Appointment)
                .join(TimeSlot, Appointment.time_slot_id == TimeSlot.id)
                .options(
                    joinedload(Appointment.time_slot),
                    joinedload(Appointment.client),
                    joinedload(Appointment.provider),
                )
                .where(
                    Appointment.status == AppointmentStatus.CONFIRMED,
                    Appointment.reminder_sent.is_(False),
                    TimeSlot.start_at > now_utc,
                    TimeSlot.start_at <= window_end,
                )
                .order_by(TimeSlot.start_at.asc()),
            ),
        )

        for appointment in appointments:
            chat_id = appointment.client.telegram_chat_id
            if chat_id is None:
                continue
            text = format_appointment_reminder(appointment)
            if send_telegram_message(chat_id, text):
                appointment.reminder_sent = True
                sent_count += 1

        if sent_count > 0:
            session.commit()
        return sent_count
    finally:
        if owns_session:
            session.close()


def main() -> None:
    """Cron orqali ishga tushiriladigan eslatmalar skripti."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )
    sent = send_due_reminders()
    logger.info("Yuborilgan eslatmalar soni: %d", sent)


if __name__ == "__main__":
    main()
