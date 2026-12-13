from datetime import date
from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Query, Response, status

from app.api.deps import CurrentProvider, DbSession, ProviderUser
from app.models.appointment import Appointment, AppointmentStatus
from app.models.provider import ServiceProvider
from app.models.service import Service
from app.models.time_slot import SlotStatus, TimeSlot
from app.models.working_hours import WorkingHours
from app.notifications.telegram import (
    notify_appointment_cancelled,
    notify_appointment_confirmed,
)
from app.schemas.appointment import (
    AppointmentCancelProvider,
    AppointmentDetailRead,
    AppointmentRead,
)
from app.schemas.common import ErrorResponse
from app.schemas.provider import ProviderCreate, ProviderRead, ProviderUpdate
from app.schemas.service import ServiceCreate, ServiceRead, ServiceUpdate
from app.schemas.time_slot import (
    TimeSlotCreate,
    TimeSlotGenerateRequest,
    TimeSlotGenerateResponse,
    TimeSlotRead,
    TimeSlotUpdate,
)
from app.schemas.working_hours import WorkingHoursBulkUpdate, WorkingHoursRead
from app.services import booking_service, provider_service, slot_service

router = APIRouter(prefix="/provider", tags=["Provider"])


@router.post(
    "/profile",
    response_model=ProviderRead,
    status_code=status.HTTP_201_CREATED,
    summary="Provider profilini yaratish",
    responses={409: {"model": ErrorResponse}},
)
def create_profile(
    data: ProviderCreate,
    user: ProviderUser,
    db: DbSession,
) -> ServiceProvider:
    """Provider foydalanuvchisi uchun biznes profili yaratadi."""
    return provider_service.create_profile(db, user, data)


@router.get(
    "/profile",
    response_model=ProviderRead,
    summary="O'z provider profili",
    responses={400: {"model": ErrorResponse}},
)
def get_profile(
    provider: CurrentProvider,
) -> ServiceProvider:
    """Joriy provider'ning biznes profilini qaytaradi."""
    return provider


@router.patch(
    "/profile",
    response_model=ProviderRead,
    summary="Provider profilini tahrirlash",
    responses={400: {"model": ErrorResponse}},
)
def update_profile(
    data: ProviderUpdate,
    provider: CurrentProvider,
    db: DbSession,
) -> ServiceProvider:
    """Joriy provider profilini yangilaydi."""
    return provider_service.update_profile(db, provider, data)


@router.get(
    "/services",
    response_model=list[ServiceRead],
    summary="O'z xizmatlari ro'yxati",
)
def list_services(
    provider: CurrentProvider,
    db: DbSession,
) -> list[Service]:
    """Provider'ning barcha (faol va nofaol) xizmatlarini qaytaradi."""
    return provider_service.list_provider_services(db, provider)


@router.post(
    "/services",
    response_model=ServiceRead,
    status_code=status.HTTP_201_CREATED,
    summary="Yangi xizmat qo'shish",
    responses={400: {"model": ErrorResponse}},
)
def create_service(
    data: ServiceCreate,
    provider: CurrentProvider,
    db: DbSession,
) -> Service:
    """Provider uchun yangi xizmat turini yaratadi."""
    return provider_service.create_service(db, provider, data)


@router.patch(
    "/services/{service_id}",
    response_model=ServiceRead,
    summary="Xizmatni tahrirlash",
    responses={404: {"model": ErrorResponse}},
)
def update_service(
    service_id: int,
    data: ServiceUpdate,
    provider: CurrentProvider,
    db: DbSession,
) -> Service:
    """Provider'ning o'z xizmatini yangilaydi."""
    return provider_service.update_service(db, provider, service_id, data)


@router.delete(
    "/services/{service_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Xizmatni o'chirish",
    responses={404: {"model": ErrorResponse}, 409: {"model": ErrorResponse}},
)
def delete_service(
    service_id: int,
    provider: CurrentProvider,
    db: DbSession,
) -> Response:
    """Navbati bo'lmagan xizmatni o'chiradi."""
    provider_service.delete_service(db, provider, service_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get(
    "/working-hours",
    response_model=list[WorkingHoursRead],
    summary="Haftalik ish vaqti",
)
def get_working_hours(
    provider: CurrentProvider,
    db: DbSession,
) -> list[WorkingHours]:
    """Provider'ning haftalik ish vaqtini qaytaradi."""
    return provider_service.get_working_hours(db, provider)


@router.put(
    "/working-hours",
    response_model=list[WorkingHoursRead],
    summary="Haftalik ish vaqtini saqlash",
)
def put_working_hours(
    data: WorkingHoursBulkUpdate,
    provider: CurrentProvider,
    db: DbSession,
) -> list[WorkingHours]:
    """Butun hafta (0..6) uchun ish vaqtini bir so'rovda saqlaydi."""
    return provider_service.put_working_hours(db, provider, data)


@router.get(
    "/slots",
    response_model=list[TimeSlotRead],
    summary="O'z slotlari ro'yxati",
)
def list_slots(
    provider: CurrentProvider,
    db: DbSession,
    date_from: Annotated[date | None, Query()] = None,
    date_to: Annotated[date | None, Query()] = None,
    slot_status: Annotated[SlotStatus | None, Query(alias="status")] = None,
) -> list[TimeSlot]:
    """Provider'ning slotlarini sana oralig'i va status bo'yicha qaytaradi."""
    return slot_service.list_provider_slots(db, provider, date_from, date_to, slot_status)


@router.post(
    "/slots",
    response_model=TimeSlotRead,
    status_code=status.HTTP_201_CREATED,
    summary="Qo'lda slot yaratish",
    responses={400: {"model": ErrorResponse}, 409: {"model": ErrorResponse}},
)
def create_slot(
    data: TimeSlotCreate,
    provider: CurrentProvider,
    db: DbSession,
) -> TimeSlot:
    """Kelajakdagi bitta vaqt slotini qo'lda yaratadi."""
    return slot_service.create_slot(db, provider, data)


@router.post(
    "/slots/generate",
    response_model=TimeSlotGenerateResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Ish vaqti asosida slotlar generatsiyasi",
)
def generate_slots(
    data: TimeSlotGenerateRequest,
    provider: CurrentProvider,
    db: DbSession,
) -> TimeSlotGenerateResponse:
    """Ish vaqti jadvaliga ko'ra bo'sh slotlarni avtomatik yaratadi."""
    return slot_service.generate_slots(db, provider, data)


@router.patch(
    "/slots/{slot_id}",
    response_model=TimeSlotRead,
    summary="Slotni bloklash / blokdan chiqarish",
    responses={404: {"model": ErrorResponse}, 409: {"model": ErrorResponse}},
)
def update_slot(
    slot_id: int,
    data: TimeSlotUpdate,
    provider: CurrentProvider,
    db: DbSession,
) -> TimeSlot:
    """Slot statusini `blocked` yoki `available` ga o'zgartiradi."""
    return slot_service.update_slot(db, provider, slot_id, data)


@router.delete(
    "/slots/{slot_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Slotni o'chirish",
    responses={404: {"model": ErrorResponse}, 409: {"model": ErrorResponse}},
)
def delete_slot(
    slot_id: int,
    provider: CurrentProvider,
    db: DbSession,
) -> Response:
    """Band qilinmagan slotni o'chiradi."""
    slot_service.delete_slot(db, provider, slot_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get(
    "/appointments",
    response_model=list[AppointmentDetailRead],
    summary="Provider navbatlari ro'yxati",
)
def list_appointments(
    provider: CurrentProvider,
    db: DbSession,
    appointment_status: Annotated[AppointmentStatus | None, Query(alias="status")] = None,
    slot_date: Annotated[date | None, Query(alias="date")] = None,
) -> list[Appointment]:
    """Provider'ning navbatlarini status va sana bo'yicha qaytaradi."""
    return booking_service.list_provider_appointments(
        db,
        provider,
        status=appointment_status,
        slot_date=slot_date,
    )


@router.post(
    "/appointments/{appointment_id}/confirm",
    response_model=AppointmentRead,
    summary="Navbatni tasdiqlash",
    responses={
        400: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
        409: {"model": ErrorResponse},
    },
)
def confirm_appointment(
    appointment_id: int,
    background_tasks: BackgroundTasks,
    provider: CurrentProvider,
    db: DbSession,
) -> Appointment:
    """`pending` holatidagi navbatni `confirmed` holatiga o'tkazadi."""
    appointment = booking_service.confirm_appointment(db, provider, appointment_id)
    background_tasks.add_task(notify_appointment_confirmed, appointment.id)
    return appointment


@router.post(
    "/appointments/{appointment_id}/cancel",
    response_model=AppointmentRead,
    summary="Navbatni bekor qilish (provider)",
    responses={
        400: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
        409: {"model": ErrorResponse},
    },
)
def cancel_appointment(
    appointment_id: int,
    data: AppointmentCancelProvider,
    background_tasks: BackgroundTasks,
    provider: CurrentProvider,
    db: DbSession,
) -> Appointment:
    """Provider o'z navbatini majburiy sabab bilan bekor qiladi."""
    appointment = booking_service.cancel_by_provider(db, provider, appointment_id, data)
    background_tasks.add_task(notify_appointment_cancelled, appointment.id)
    return appointment
