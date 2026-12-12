from fastapi import APIRouter, Response, status

from app.api.deps import CurrentProvider, DbSession, ProviderUser
from app.models.provider import ServiceProvider
from app.models.service import Service
from app.models.working_hours import WorkingHours
from app.schemas.common import ErrorResponse
from app.schemas.provider import ProviderCreate, ProviderRead, ProviderUpdate
from app.schemas.service import ServiceCreate, ServiceRead, ServiceUpdate
from app.schemas.working_hours import WorkingHoursBulkUpdate, WorkingHoursRead
from app.services import provider_service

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
