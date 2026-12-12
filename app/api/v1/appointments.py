from typing import Annotated

from fastapi import APIRouter, Body, Query, status

from app.api.deps import ClientUser, DbSession
from app.models.appointment import Appointment, AppointmentStatus
from app.schemas.appointment import (
    AppointmentCancelClient,
    AppointmentCreate,
    AppointmentDetailRead,
    AppointmentRead,
)
from app.schemas.common import ErrorResponse, Page
from app.services import booking_service

router = APIRouter(prefix="/appointments", tags=["Appointments"])


@router.post(
    "",
    response_model=AppointmentRead,
    status_code=status.HTTP_201_CREATED,
    summary="Navbat band qilish",
    responses={
        400: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
        409: {"model": ErrorResponse},
    },
)
def create_appointment(
    data: AppointmentCreate,
    client: ClientUser,
    db: DbSession,
) -> Appointment:
    """Mijoz uchun xizmat va bo'sh vaqt slotini band qiladi."""
    return booking_service.book_appointment(db, client, data)


@router.get(
    "/my",
    response_model=Page[AppointmentRead],
    summary="Mening navbatlarim tarixi",
)
def list_my_appointments(
    client: ClientUser,
    db: DbSession,
    appointment_status: Annotated[AppointmentStatus | None, Query(alias="status")] = None,
    page: Annotated[int, Query(ge=1)] = 1,
    size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> Page[AppointmentRead]:
    """Mijozning barcha navbatlarini status filtri va pagination bilan qaytaradi."""
    return booking_service.list_client_appointments(
        db,
        client,
        status=appointment_status,
        page=page,
        size=size,
    )


@router.get(
    "/{appointment_id}",
    response_model=AppointmentDetailRead,
    summary="Bitta navbat tafsiloti",
    responses={404: {"model": ErrorResponse}},
)
def get_appointment(
    appointment_id: int,
    client: ClientUser,
    db: DbSession,
) -> Appointment:
    """Faqat mijozning o'z navbati ma'lumotlarini qaytaradi."""
    return booking_service.get_client_appointment(db, client, appointment_id)


@router.post(
    "/{appointment_id}/cancel",
    response_model=AppointmentRead,
    summary="Navbatni bekor qilish (mijoz)",
    responses={
        400: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
        409: {"model": ErrorResponse},
    },
)
def cancel_appointment(
    appointment_id: int,
    client: ClientUser,
    db: DbSession,
    data: Annotated[AppointmentCancelClient | None, Body()] = None,
) -> Appointment:
    """Mijoz o'z navbatini ixtiyoriy sabab bilan bekor qiladi."""
    return booking_service.cancel_by_client(db, client, appointment_id, data)
