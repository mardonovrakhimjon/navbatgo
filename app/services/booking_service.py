import math
from datetime import UTC, date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from app.core.config import settings
from app.core.exceptions import BusinessError
from app.models.appointment import Appointment, AppointmentStatus, CancelledBy
from app.models.provider import ServiceProvider
from app.models.service import Service
from app.models.time_slot import SlotStatus, TimeSlot
from app.models.user import User
from app.schemas.appointment import (
    AppointmentCancelClient,
    AppointmentCancelProvider,
    AppointmentCreate,
    AppointmentRead,
)
from app.schemas.common import Page

ALLOWED_TRANSITIONS: dict[AppointmentStatus, set[AppointmentStatus]] = {
    AppointmentStatus.PENDING: {
        AppointmentStatus.CONFIRMED,
        AppointmentStatus.CANCELLED,
    },
    AppointmentStatus.CONFIRMED: {
        AppointmentStatus.CANCELLED,
        AppointmentStatus.COMPLETED,
    },
    AppointmentStatus.CANCELLED: set(),
    AppointmentStatus.COMPLETED: set(),
}


def _ensure_transition(current: AppointmentStatus, target: AppointmentStatus) -> None:
    """Navbat holati ruxsat etilgan o'tishlar jadvaliga mosligini tekshiradi (BR-11)."""
    if target not in ALLOWED_TRANSITIONS[current]:
        raise BusinessError(
            code="invalid_status_transition",
            message="Navbatni bu holatga o'tkazib bo'lmaydi.",
            status_code=409,
        )


def _load_appointment(db: Session, appointment_id: int) -> Appointment:
    """Navbatni bog'langan ma'lumotlari bilan birga (N+1 siz) qayta yuklaydi."""
    appointment = db.scalar(
        select(Appointment)
        .options(
            joinedload(Appointment.time_slot),
            joinedload(Appointment.provider),
            joinedload(Appointment.client),
        )
        .where(Appointment.id == appointment_id),
    )
    if appointment is None:
        raise BusinessError(
            code="appointment_not_found",
            message="Navbat topilmadi.",
            status_code=404,
        )
    return appointment


def book_appointment(
    db: Session,
    client: User,
    data: AppointmentCreate,
) -> Appointment:
    """Mijoz uchun bo'sh vaqt slotini SELECT ... FOR UPDATE bilan band qiladi."""
    service = db.get(Service, data.service_id)
    if service is None:
        raise BusinessError(
            code="service_not_found",
            message="Xizmat topilmadi.",
            status_code=404,
        )
    if not service.is_active:
        raise BusinessError(
            code="service_inactive",
            message="Bu xizmat hozir mavjud emas.",
            status_code=400,
        )

    slot = db.scalar(
        select(TimeSlot)
        .where(TimeSlot.id == data.time_slot_id)
        .with_for_update(),
    )
    if slot is None:
        raise BusinessError(
            code="slot_not_found",
            message="Vaqt topilmadi.",
            status_code=404,
        )

    if slot.provider_id != service.provider_id:
        raise BusinessError(
            code="slot_service_mismatch",
            message="Xizmat va vaqt bitta ustaga tegishli emas.",
            status_code=400,
        )

    provider = db.get(ServiceProvider, service.provider_id)
    if provider is None or not provider.is_active:
        raise BusinessError(
            code="provider_not_found",
            message="Xizmat ko'rsatuvchi faol emas.",
            status_code=404,
        )

    if slot.start_at <= datetime.now(UTC):
        raise BusinessError(
            code="slot_in_past",
            message="O'tgan vaqtni band qilib bo'lmaydi.",
            status_code=400,
        )

    if slot.status != SlotStatus.AVAILABLE:
        raise BusinessError(
            code="slot_not_available",
            message="Bu vaqt allaqachon band qilingan.",
            status_code=409,
        )

    if (slot.end_at - slot.start_at) < timedelta(minutes=service.duration_minutes):
        raise BusinessError(
            code="service_too_long",
            message="Xizmat davomiyligi tanlangan vaqtga sig'maydi.",
            status_code=400,
        )

    appointment = Appointment(
        client_id=client.id,
        provider_id=service.provider_id,
        service_id=service.id,
        time_slot_id=slot.id,
        service_name=service.name,
        price=service.price,
        status=AppointmentStatus.PENDING,
        note=data.note,
    )
    slot.status = SlotStatus.BOOKED
    db.add(appointment)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise BusinessError(
            code="slot_not_available",
            message="Bu vaqt allaqachon band qilingan.",
            status_code=409,
        )

    return _load_appointment(db, appointment.id)


def list_client_appointments(
    db: Session,
    client: User,
    status: AppointmentStatus | None = None,
    page: int = 1,
    size: int = 20,
) -> Page[AppointmentRead]:
    """Mijozning o'z navbatlari tarixini sahifalash va status filtri bilan qaytaradi (BR-3)."""
    base_stmt = select(Appointment).where(Appointment.client_id == client.id)
    if status is not None:
        base_stmt = base_stmt.where(Appointment.status == status)

    total = db.scalar(select(func.count()).select_from(base_stmt.subquery())) or 0
    pages = math.ceil(total / size) if total > 0 else 0
    offset = (page - 1) * size

    rows = list(
        db.scalars(
            base_stmt.options(
                joinedload(Appointment.time_slot),
                joinedload(Appointment.provider),
            )
            .order_by(Appointment.created_at.desc(), Appointment.id.desc())
            .offset(offset)
            .limit(size),
        ),
    )
    return Page[AppointmentRead](
        items=[AppointmentRead.model_validate(item) for item in rows],
        total=total,
        page=page,
        size=size,
        pages=pages,
    )


def get_client_appointment(
    db: Session,
    client: User,
    appointment_id: int,
) -> Appointment:
    """Faqat mijozning o'z navbatini qaytaradi, aks holda 404 tashlaydi (BR-3)."""
    appointment = db.scalar(
        select(Appointment)
        .options(
            joinedload(Appointment.time_slot),
            joinedload(Appointment.provider),
            joinedload(Appointment.client),
        )
        .where(
            Appointment.id == appointment_id,
            Appointment.client_id == client.id,
        ),
    )
    if appointment is None:
        raise BusinessError(
            code="appointment_not_found",
            message="Navbat topilmadi.",
            status_code=404,
        )
    return appointment


def list_provider_appointments(
    db: Session,
    provider: ServiceProvider,
    status: AppointmentStatus | None = None,
    slot_date: date | None = None,
) -> list[Appointment]:
    """Provider'ning o'z navbatlarini status va sana bo'yicha qaytaradi (BR-2)."""
    stmt = (
        select(Appointment)
        .join(TimeSlot, Appointment.time_slot_id == TimeSlot.id)
        .options(
            joinedload(Appointment.time_slot),
            joinedload(Appointment.provider),
            joinedload(Appointment.client),
        )
        .where(Appointment.provider_id == provider.id)
    )
    if status is not None:
        stmt = stmt.where(Appointment.status == status)
    if slot_date is not None:
        tz = ZoneInfo(settings.TIMEZONE)
        day_start = datetime.combine(slot_date, time.min, tzinfo=tz)
        day_end = datetime.combine(slot_date + timedelta(days=1), time.min, tzinfo=tz)
        stmt = stmt.where(TimeSlot.start_at >= day_start, TimeSlot.start_at < day_end)

    return list(db.scalars(stmt.order_by(TimeSlot.start_at.asc(), Appointment.id.asc())))


def confirm_appointment(
    db: Session,
    provider: ServiceProvider,
    appointment_id: int,
) -> Appointment:
    """Provider tomonidan `pending` navbatni tasdiqlaydi."""
    appointment = db.scalar(
        select(Appointment)
        .where(
            Appointment.id == appointment_id,
            Appointment.provider_id == provider.id,
        )
        .with_for_update(),
    )
    if appointment is None:
        raise BusinessError(
            code="appointment_not_found",
            message="Navbat topilmadi.",
            status_code=404,
        )

    _ensure_transition(appointment.status, AppointmentStatus.CONFIRMED)

    slot = db.get(TimeSlot, appointment.time_slot_id)
    now_utc = datetime.now(UTC)
    if slot is not None and slot.start_at <= now_utc:
        raise BusinessError(
            code="appointment_started",
            message="Boshlangan uchrashuvni tasdiqlab bo'lmaydi.",
            status_code=400,
        )

    appointment.status = AppointmentStatus.CONFIRMED
    appointment.confirmed_at = now_utc
    db.commit()
    return _load_appointment(db, appointment.id)


def _apply_cancellation(
    db: Session,
    appointment: Appointment,
    cancelled_by: CancelledBy,
    reason: str | None,
) -> Appointment:
    """Navbatni bekor qilish va kelajakdagi slotni ozod qilish uchun umumiy helper."""
    _ensure_transition(appointment.status, AppointmentStatus.CANCELLED)

    slot = db.scalar(
        select(TimeSlot)
        .where(TimeSlot.id == appointment.time_slot_id)
        .with_for_update(),
    )
    now_utc = datetime.now(UTC)
    if slot is not None and slot.start_at <= now_utc:
        raise BusinessError(
            code="appointment_started",
            message="Boshlangan uchrashuvni bekor qilib bo'lmaydi.",
            status_code=400,
        )

    appointment.status = AppointmentStatus.CANCELLED
    appointment.cancelled_by = cancelled_by
    appointment.cancel_reason = reason
    appointment.cancelled_at = now_utc

    if slot is not None and slot.start_at > now_utc and slot.status == SlotStatus.BOOKED:
        slot.status = SlotStatus.AVAILABLE

    db.commit()
    return _load_appointment(db, appointment.id)


def cancel_by_client(
    db: Session,
    client: User,
    appointment_id: int,
    data: AppointmentCancelClient | None = None,
) -> Appointment:
    """Mijoz tomonidan o'z navbatini bekor qiladi (BR-3, BR-5, BR-10)."""
    appointment = db.scalar(
        select(Appointment)
        .where(
            Appointment.id == appointment_id,
            Appointment.client_id == client.id,
        )
        .with_for_update(),
    )
    if appointment is None:
        raise BusinessError(
            code="appointment_not_found",
            message="Navbat topilmadi.",
            status_code=404,
        )
    reason = data.reason if data is not None else None
    return _apply_cancellation(db, appointment, CancelledBy.CLIENT, reason)


def cancel_by_provider(
    db: Session,
    provider: ServiceProvider,
    appointment_id: int,
    data: AppointmentCancelProvider,
) -> Appointment:
    """Provider tomonidan o'z navbatini majburiy sabab bilan bekor qiladi (BR-2, BR-5, BR-10)."""
    appointment = db.scalar(
        select(Appointment)
        .where(
            Appointment.id == appointment_id,
            Appointment.provider_id == provider.id,
        )
        .with_for_update(),
    )
    if appointment is None:
        raise BusinessError(
            code="appointment_not_found",
            message="Navbat topilmadi.",
            status_code=404,
        )
    return _apply_cancellation(db, appointment, CancelledBy.PROVIDER, data.reason)
