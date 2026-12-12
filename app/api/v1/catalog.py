from datetime import date
from typing import Annotated

from fastapi import APIRouter, Query

from app.api.deps import DbSession
from app.models.provider import ProviderCategory, ServiceProvider
from app.models.service import Service
from app.models.time_slot import TimeSlot
from app.schemas.common import ErrorResponse, Page
from app.schemas.provider import ProviderRead
from app.schemas.service import ServiceRead
from app.schemas.time_slot import TimeSlotPublicRead
from app.services import catalog_service

router = APIRouter(prefix="/providers", tags=["Catalog"])


@router.get(
    "",
    response_model=Page[ProviderRead],
    summary="Faol provider'lar katalogi",
)
def list_providers(
    db: DbSession,
    category: Annotated[ProviderCategory | None, Query()] = None,
    search: Annotated[str | None, Query(max_length=100)] = None,
    page: Annotated[int, Query(ge=1)] = 1,
    size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> Page[ProviderRead]:
    """Barcha faol xizmat ko'rsatuvchilarni kategoriya, qidiruv va sahifalash bilan qaytaradi."""
    return catalog_service.list_active_providers(
        db,
        category=category,
        search=search,
        page=page,
        size=size,
    )


@router.get(
    "/{provider_id}",
    response_model=ProviderRead,
    summary="Provider haqida batafsil",
    responses={404: {"model": ErrorResponse}},
)
def get_provider(
    provider_id: int,
    db: DbSession,
) -> ServiceProvider:
    """Faol provider profilini qaytaradi."""
    return catalog_service.get_active_provider(db, provider_id)


@router.get(
    "/{provider_id}/services",
    response_model=list[ServiceRead],
    summary="Provider'ning faol xizmatlari",
    responses={404: {"model": ErrorResponse}},
)
def list_provider_services(
    provider_id: int,
    db: DbSession,
) -> list[Service]:
    """Faol provider'ning faqat faol xizmatlarini qaytaradi."""
    return catalog_service.list_provider_active_services(db, provider_id)


@router.get(
    "/{provider_id}/slots",
    response_model=list[TimeSlotPublicRead],
    summary="Provider'ning bo'sh va kelajakdagi slotlari",
    responses={400: {"model": ErrorResponse}, 404: {"model": ErrorResponse}},
)
def list_provider_slots(
    provider_id: int,
    db: DbSession,
    slot_date: Annotated[date | None, Query(alias="date")] = None,
    service_id: Annotated[int | None, Query()] = None,
) -> list[TimeSlot]:
    """Mijozlar uchun faqat bo'sh va kelajakdagi slotlarni qaytaradi."""
    return catalog_service.list_provider_available_slots(
        db,
        provider_id=provider_id,
        slot_date=slot_date,
        service_id=service_id,
    )
