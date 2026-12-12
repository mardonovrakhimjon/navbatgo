from datetime import UTC, date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import BusinessError
from app.models.appointment import Appointment
from app.models.provider import ServiceProvider
from app.models.time_slot import SlotStatus, TimeSlot
from app.models.working_hours import WorkingHours
from app.schemas.time_slot import (
    TimeSlotCreate,
    TimeSlotGenerateRequest,
    TimeSlotGenerateResponse,
    TimeSlotUpdate,
)


def list_provider_slots(
    db: Session,
    provider: ServiceProvider,
    date_from: date | None = None,
    date_to: date | None = None,
    status: SlotStatus | None = None,
) -> list[TimeSlot]:
    """Provider'ning slotlarini sana oralig'i va status bo'yicha qaytaradi."""
    tz = ZoneInfo(settings.TIMEZONE)
    stmt = select(TimeSlot).where(TimeSlot.provider_id == provider.id)

    if date_from is not None:
        start_bound = datetime.combine(date_from, time.min, tzinfo=tz)
        stmt = stmt.where(TimeSlot.start_at >= start_bound)
    if date_to is not None:
        end_bound = datetime.combine(date_to + timedelta(days=1), time.min, tzinfo=tz)
        stmt = stmt.where(TimeSlot.start_at < end_bound)
    if status is not None:
        stmt = stmt.where(TimeSlot.status == status)

    stmt = stmt.order_by(TimeSlot.start_at)
    return list(db.scalars(stmt))


def _has_overlap(
    db: Session,
    provider_id: int,
    start_at: datetime,
    end_at: datetime,
) -> bool:
    """Berilgan vaqt oralig'i mavjud slot bilan kesishishini tekshiradi."""
    existing_id = db.scalar(
        select(TimeSlot.id)
        .where(
            TimeSlot.provider_id == provider_id,
            TimeSlot.start_at < end_at,
            TimeSlot.end_at > start_at,
        )
        .limit(1),
    )
    return existing_id is not None


def create_slot(
    db: Session,
    provider: ServiceProvider,
    data: TimeSlotCreate,
) -> TimeSlot:
    """Provider uchun qo'lda bitta yangi slot yaratadi."""
    if data.start_at <= datetime.now(UTC):
        raise BusinessError(
            code="slot_in_past",
            message="O'tgan vaqtga slot yaratib bo'lmaydi.",
            status_code=400,
        )

    if _has_overlap(db, provider.id, data.start_at, data.end_at):
        raise BusinessError(
            code="slot_overlap",
            message="Bu vaqt mavjud slot bilan kesishadi.",
            status_code=409,
        )

    slot = TimeSlot(
        provider_id=provider.id,
        start_at=data.start_at,
        end_at=data.end_at,
        status=SlotStatus.AVAILABLE,
    )
    db.add(slot)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise BusinessError(
            code="slot_overlap",
            message="Bu vaqt mavjud slot bilan kesishadi.",
            status_code=409,
        )
    db.refresh(slot)
    return slot


def generate_slots(
    db: Session,
    provider: ServiceProvider,
    data: TimeSlotGenerateRequest,
) -> TimeSlotGenerateResponse:
    """Provider ish vaqti asosida idempotent tarzda slotlar generatsiya qiladi."""
    tz = ZoneInfo(settings.TIMEZONE)
    now_utc = datetime.now(UTC)

    working_hours_map = {
        wh.weekday: wh
        for wh in db.scalars(
            select(WorkingHours).where(WorkingHours.provider_id == provider.id),
        )
    }

    range_start = datetime.combine(data.date_from, time.min, tzinfo=tz)
    range_end = datetime.combine(data.date_to + timedelta(days=1), time.min, tzinfo=tz)
    existing_intervals: list[tuple[datetime, datetime]] = list(
        db.execute(
            select(TimeSlot.start_at, TimeSlot.end_at).where(
                TimeSlot.provider_id == provider.id,
                TimeSlot.start_at < range_end,
                TimeSlot.end_at > range_start,
            ),
        ).all(),
    )

    slot_delta = timedelta(minutes=data.slot_minutes)
    created = 0
    skipped = 0
    new_slots: list[TimeSlot] = []

    current_day = data.date_from
    while current_day <= data.date_to:
        wh = working_hours_map.get(current_day.weekday())
        if wh is not None and not wh.is_day_off and wh.start_time and wh.end_time:
            slot_start = datetime.combine(current_day, wh.start_time, tzinfo=tz)
            work_end = datetime.combine(current_day, wh.end_time, tzinfo=tz)

            while slot_start + slot_delta <= work_end:
                slot_end = slot_start + slot_delta
                overlaps = any(
                    ex_start < slot_end and ex_end > slot_start
                    for ex_start, ex_end in existing_intervals
                )
                if slot_start <= now_utc or overlaps:
                    skipped += 1
                else:
                    new_slots.append(
                        TimeSlot(
                            provider_id=provider.id,
                            start_at=slot_start,
                            end_at=slot_end,
                            status=SlotStatus.AVAILABLE,
                        ),
                    )
                    existing_intervals.append((slot_start, slot_end))
                    created += 1
                slot_start = slot_end

        current_day += timedelta(days=1)

    if new_slots:
        db.add_all(new_slots)
        db.commit()

    return TimeSlotGenerateResponse(created=created, skipped=skipped)


def _get_owned_slot(
    db: Session,
    provider: ServiceProvider,
    slot_id: int,
) -> TimeSlot:
    """Faqat joriy provider'ga tegishli slotni oladi, aks holda 404 tashlaydi."""
    slot = db.scalar(
        select(TimeSlot).where(
            TimeSlot.id == slot_id,
            TimeSlot.provider_id == provider.id,
        ),
    )
    if slot is None:
        raise BusinessError(
            code="slot_not_found",
            message="Vaqt sloti topilmadi.",
            status_code=404,
        )
    return slot


def update_slot(
    db: Session,
    provider: ServiceProvider,
    slot_id: int,
    data: TimeSlotUpdate,
) -> TimeSlot:
    """Bo'sh slotni bloklaydi yoki blokdan chiqaradi (`booked` bo'lsa 409)."""
    slot = _get_owned_slot(db, provider, slot_id)
    if slot.status == SlotStatus.BOOKED:
        raise BusinessError(
            code="slot_booked",
            message="Band qilingan slotni o'zgartirib bo'lmaydi.",
            status_code=409,
        )
    slot.status = SlotStatus(data.status)
    db.commit()
    db.refresh(slot)
    return slot


def delete_slot(
    db: Session,
    provider: ServiceProvider,
    slot_id: int,
) -> None:
    """Bo'sh/bloklangan slotni o'chiradi (`booked` bo'lsa 409)."""
    slot = _get_owned_slot(db, provider, slot_id)
    if slot.status == SlotStatus.BOOKED:
        raise BusinessError(
            code="slot_booked",
            message="Band qilingan slotni o'zgartirib bo'lmaydi.",
            status_code=409,
        )
    has_history = db.scalar(
        select(Appointment.id).where(Appointment.time_slot_id == slot.id).limit(1),
    )
    if has_history is not None:
        raise BusinessError(
            code="slot_booked",
            message="Navbat tarixi mavjud slotni o'chirib bo'lmaydi. Uni bloklang.",
            status_code=409,
        )
    db.delete(slot)
    db.commit()
