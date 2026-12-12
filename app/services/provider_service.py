from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import BusinessError
from app.models.appointment import Appointment
from app.models.provider import ServiceProvider
from app.models.service import Service
from app.models.user import User
from app.models.working_hours import WorkingHours
from app.schemas.provider import ProviderCreate, ProviderUpdate
from app.schemas.service import ServiceCreate, ServiceUpdate
from app.schemas.working_hours import WorkingHoursBulkUpdate


def create_profile(db: Session, user: User, data: ProviderCreate) -> ServiceProvider:
    """Provider foydalanuvchisi uchun biznes profili yaratadi."""
    existing = db.scalar(select(ServiceProvider).where(ServiceProvider.user_id == user.id))
    if existing is not None:
        raise BusinessError(
            code="profile_exists",
            message="Profil allaqachon mavjud.",
            status_code=409,
        )

    profile = ServiceProvider(
        user_id=user.id,
        business_name=data.business_name,
        category=data.category,
        description=data.description,
        address=data.address,
        phone_number=data.phone_number,
    )
    db.add(profile)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise BusinessError(
            code="profile_exists",
            message="Profil allaqachon mavjud.",
            status_code=409,
        )
    db.refresh(profile)
    return profile


def update_profile(
    db: Session,
    provider: ServiceProvider,
    data: ProviderUpdate,
) -> ServiceProvider:
    """Provider biznes profilini tahrirlaydi."""
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(provider, field, value)
    db.commit()
    db.refresh(provider)
    return provider


def list_provider_services(db: Session, provider: ServiceProvider) -> list[Service]:
    """Provider'ning barcha (faol va nofaol) xizmatlarini qaytaradi."""
    return list(
        db.scalars(
            select(Service)
            .where(Service.provider_id == provider.id)
            .order_by(Service.id),
        ),
    )


def create_service(
    db: Session,
    provider: ServiceProvider,
    data: ServiceCreate,
) -> Service:
    """Provider uchun yangi xizmat yaratadi."""
    service = Service(
        provider_id=provider.id,
        name=data.name,
        description=data.description,
        price=data.price,
        duration_minutes=data.duration_minutes,
    )
    db.add(service)
    db.commit()
    db.refresh(service)
    return service


def _get_owned_service(
    db: Session,
    provider: ServiceProvider,
    service_id: int,
) -> Service:
    """Faqat joriy provider'ga tegishli xizmatni oladi, aks holda 404 tashlaydi."""
    service = db.scalar(
        select(Service).where(
            Service.id == service_id,
            Service.provider_id == provider.id,
        ),
    )
    if service is None:
        raise BusinessError(
            code="service_not_found",
            message="Xizmat topilmadi.",
            status_code=404,
        )
    return service


def update_service(
    db: Session,
    provider: ServiceProvider,
    service_id: int,
    data: ServiceUpdate,
) -> Service:
    """Provider'ning o'z xizmatini tahrirlaydi."""
    service = _get_owned_service(db, provider, service_id)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(service, field, value)
    db.commit()
    db.refresh(service)
    return service


def delete_service(
    db: Session,
    provider: ServiceProvider,
    service_id: int,
) -> None:
    """Navbati bo'lmagan xizmatni o'chiradi, navbati bo'lsa 409 tashlaydi."""
    service = _get_owned_service(db, provider, service_id)
    has_appointments = db.scalar(
        select(Appointment.id).where(Appointment.service_id == service.id).limit(1),
    )
    if has_appointments is not None:
        raise BusinessError(
            code="service_has_appointments",
            message="Navbati bor xizmatni o'chirib bo'lmaydi. Uni nofaol qiling.",
            status_code=409,
        )
    db.delete(service)
    db.commit()


def get_working_hours(db: Session, provider: ServiceProvider) -> list[WorkingHours]:
    """Provider'ning haftalik ish vaqti ro'yxatini qaytaradi."""
    return list(
        db.scalars(
            select(WorkingHours)
            .where(WorkingHours.provider_id == provider.id)
            .order_by(WorkingHours.weekday),
        ),
    )


def put_working_hours(
    db: Session,
    provider: ServiceProvider,
    data: WorkingHoursBulkUpdate,
) -> list[WorkingHours]:
    """Haftaning barcha 7 kuni uchun ish vaqtini saqlaydi yoki yangilaydi."""
    existing = {
        wh.weekday: wh
        for wh in db.scalars(
            select(WorkingHours).where(WorkingHours.provider_id == provider.id),
        )
    }

    for day in sorted(data.days, key=lambda item: item.weekday):
        record = existing.get(day.weekday)
        if record is None:
            record = WorkingHours(
                provider_id=provider.id,
                weekday=day.weekday,
                start_time=day.start_time,
                end_time=day.end_time,
                is_day_off=day.is_day_off,
            )
            db.add(record)
        else:
            record.start_time = day.start_time
            record.end_time = day.end_time
            record.is_day_off = day.is_day_off

    db.commit()
    return get_working_hours(db, provider)
