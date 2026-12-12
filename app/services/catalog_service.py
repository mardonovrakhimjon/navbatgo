import math
from datetime import UTC, date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import BusinessError
from app.models.provider import ProviderCategory, ServiceProvider
from app.models.service import Service
from app.models.time_slot import SlotStatus, TimeSlot
from app.schemas.common import Page
from app.schemas.provider import ProviderRead


def list_active_providers(
    db: Session,
    category: ProviderCategory | None = None,
    search: str | None = None,
    page: int = 1,
    size: int = 20,
) -> Page[ProviderRead]:
    """Faol provider'lar ro'yxatini filter va pagination bilan qaytaradi."""
    base_stmt = select(ServiceProvider).where(ServiceProvider.is_active.is_(True))

    if category is not None:
        base_stmt = base_stmt.where(ServiceProvider.category == category)

    if search is not None and search.strip():
        pattern = f"%{search.strip()}%"
        base_stmt = base_stmt.where(
            or_(
                ServiceProvider.business_name.ilike(pattern),
                ServiceProvider.description.ilike(pattern),
                ServiceProvider.address.ilike(pattern),
            ),
        )

    total = db.scalar(select(func.count()).select_from(base_stmt.subquery())) or 0
    pages = math.ceil(total / size) if total > 0 else 0
    offset = (page - 1) * size
    items = list(
        db.scalars(
            base_stmt.order_by(ServiceProvider.id).offset(offset).limit(size),
        ),
    )
    return Page[ProviderRead](
        items=[ProviderRead.model_validate(item) for item in items],
        total=total,
        page=page,
        size=size,
        pages=pages,
    )


def get_active_provider(db: Session, provider_id: int) -> ServiceProvider:
    """Faol provider profilini qaytaradi, topilmasa yoki nofaol bo'lsa 404 tashlaydi."""
    provider = db.scalar(
        select(ServiceProvider).where(
            ServiceProvider.id == provider_id,
            ServiceProvider.is_active.is_(True),
        ),
    )
    if provider is None:
        raise BusinessError(
            code="provider_not_found",
            message="Xizmat ko'rsatuvchi topilmadi.",
            status_code=404,
        )
    return provider


def list_provider_active_services(db: Session, provider_id: int) -> list[Service]:
    """Faol provider'ning faqat faol xizmatlarini qaytaradi."""
    get_active_provider(db, provider_id)
    return list(
        db.scalars(
            select(Service)
            .where(
                Service.provider_id == provider_id,
                Service.is_active.is_(True),
            )
            .order_by(Service.id),
        ),
    )


def list_provider_available_slots(
    db: Session,
    provider_id: int,
    slot_date: date | None = None,
    service_id: int | None = None,
) -> list[TimeSlot]:
    """Faol provider'ning faqat bo'sh va kelajakdagi slotlarini qaytaradi (BR-4, BR-8)."""
    get_active_provider(db, provider_id)
    now_utc = datetime.now(UTC)

    stmt = select(TimeSlot).where(
        TimeSlot.provider_id == provider_id,
        TimeSlot.status == SlotStatus.AVAILABLE,
        TimeSlot.start_at > now_utc,
    )

    if slot_date is not None:
        tz = ZoneInfo(settings.TIMEZONE)
        day_start = datetime.combine(slot_date, time.min, tzinfo=tz)
        day_end = datetime.combine(slot_date + timedelta(days=1), time.min, tzinfo=tz)
        stmt = stmt.where(
            TimeSlot.start_at >= day_start,
            TimeSlot.start_at < day_end,
        )

    if service_id is not None:
        service = db.scalar(
            select(Service).where(
                Service.id == service_id,
                Service.provider_id == provider_id,
            ),
        )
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
        min_duration = timedelta(minutes=service.duration_minutes)
        stmt = stmt.where((TimeSlot.end_at - TimeSlot.start_at) >= min_duration)

    return list(db.scalars(stmt.order_by(TimeSlot.start_at)))
