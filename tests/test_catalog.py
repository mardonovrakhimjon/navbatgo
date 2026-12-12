from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import hash_password
from app.models.provider import ProviderCategory, ServiceProvider
from app.models.service import Service
from app.models.time_slot import SlotStatus, TimeSlot
from app.models.user import User, UserRole


def test_catalog_providers_list_filter_and_pagination(
    client: TestClient,
    db: Session,
    provider_profile: ServiceProvider,
) -> None:
    """Katalogda faqat faol provider'lar chiqishi, kategoriya, qidiruv va paginationni tekshiradi."""
    inactive_user = User(
        email="inactive_prov@example.com",
        hashed_password=hash_password("Pass12345"),
        full_name="Nofaol Usta",
        phone_number="+998901112244",
        role=UserRole.PROVIDER,
    )
    repair_user = User(
        email="repair_prov@example.com",
        hashed_password=hash_password("Pass12345"),
        full_name="Kompyuter Usta",
        phone_number="+998901112255",
        role=UserRole.PROVIDER,
    )
    db.add_all([inactive_user, repair_user])
    db.flush()

    inactive_provider = ServiceProvider(
        user_id=inactive_user.id,
        business_name="Yopiq Barber",
        category=ProviderCategory.BARBERSHOP,
        description="Faol emas",
        address="Toshkent",
        phone_number="+998901112244",
        is_active=False,
    )
    repair_provider = ServiceProvider(
        user_id=repair_user.id,
        business_name="PC Doctor",
        category=ProviderCategory.REPAIR,
        description="Noutbuk ta'mirlash",
        address="Toshkent, Yunusobod",
        phone_number="+998901112255",
        is_active=True,
    )
    db.add_all([inactive_provider, repair_provider])
    db.commit()

    all_resp = client.get("/api/v1/providers", params={"page": 1, "size": 1})
    assert all_resp.status_code == 200
    body = all_resp.json()
    assert body["total"] == 2
    assert body["pages"] == 2
    assert len(body["items"]) == 1

    cat_resp = client.get("/api/v1/providers", params={"category": "repair"})
    assert cat_resp.status_code == 200
    assert cat_resp.json()["total"] == 1
    assert cat_resp.json()["items"][0]["business_name"] == "PC Doctor"

    search_resp = client.get("/api/v1/providers", params={"search": "Bekzod"})
    assert search_resp.status_code == 200
    assert search_resp.json()["total"] == 1
    assert search_resp.json()["items"][0]["id"] == provider_profile.id

    assert client.get(f"/api/v1/providers/{inactive_provider.id}").status_code == 404
    assert client.get(f"/api/v1/providers/{provider_profile.id}").status_code == 200


def test_catalog_services_only_active(
    client: TestClient,
    db: Session,
    provider_profile: ServiceProvider,
    service: Service,
) -> None:
    """Katalog faqat faol xizmatlarni qaytarishini tekshiradi."""
    inactive_service = Service(
        provider_id=provider_profile.id,
        name="Arxiv xizmat",
        price=50000,
        duration_minutes=30,
        is_active=False,
    )
    db.add(inactive_service)
    db.commit()

    resp = client.get(f"/api/v1/providers/{provider_profile.id}/services")
    assert resp.status_code == 200
    items = resp.json()
    assert len(items) == 1
    assert items[0]["id"] == service.id


def test_catalog_slots_filters_past_booked_blocked_date_and_duration(
    client: TestClient,
    db: Session,
    provider_profile: ServiceProvider,
    service: Service,
) -> None:
    """Ochiq slotlarda o'tgan, band, bloklangan va qisqa slotlar yashirilishini tekshiradi (BR-4, BR-8)."""
    tz = ZoneInfo(settings.TIMEZONE)
    target_day = (datetime.now(tz) + timedelta(days=2)).date()
    other_day = target_day + timedelta(days=1)

    long_service = Service(
        provider_id=provider_profile.id,
        name="Kompleks xizmat",
        price=150000,
        duration_minutes=60,
        is_active=True,
    )
    db.add(long_service)
    db.flush()

    day_start = datetime.combine(target_day, datetime.min.time(), tzinfo=tz).replace(hour=10)
    past_start = datetime.now(UTC) - timedelta(hours=1)

    short_available = TimeSlot(
        provider_id=provider_profile.id,
        start_at=day_start,
        end_at=day_start + timedelta(minutes=30),
        status=SlotStatus.AVAILABLE,
    )
    long_available = TimeSlot(
        provider_id=provider_profile.id,
        start_at=day_start + timedelta(hours=1),
        end_at=day_start + timedelta(hours=2),
        status=SlotStatus.AVAILABLE,
    )
    booked_slot = TimeSlot(
        provider_id=provider_profile.id,
        start_at=day_start + timedelta(hours=3),
        end_at=day_start + timedelta(hours=4),
        status=SlotStatus.BOOKED,
    )
    blocked_slot = TimeSlot(
        provider_id=provider_profile.id,
        start_at=day_start + timedelta(hours=4),
        end_at=day_start + timedelta(hours=5),
        status=SlotStatus.BLOCKED,
    )
    past_slot = TimeSlot(
        provider_id=provider_profile.id,
        start_at=past_start,
        end_at=past_start + timedelta(minutes=30),
        status=SlotStatus.AVAILABLE,
    )
    next_day_slot = TimeSlot(
        provider_id=provider_profile.id,
        start_at=datetime.combine(other_day, datetime.min.time(), tzinfo=tz).replace(hour=10),
        end_at=datetime.combine(other_day, datetime.min.time(), tzinfo=tz).replace(hour=11),
        status=SlotStatus.AVAILABLE,
    )
    db.add_all(
        [short_available, long_available, booked_slot, blocked_slot, past_slot, next_day_slot],
    )
    db.commit()

    # Umumiy so'rovda faqat kelajakdagi available slotlar (3 ta) ko'rinadi
    all_slots = client.get(f"/api/v1/providers/{provider_profile.id}/slots")
    assert all_slots.status_code == 200
    returned_ids = {item["id"] for item in all_slots.json()}
    assert returned_ids == {short_available.id, long_available.id, next_day_slot.id}

    # Sana bo'yicha filter
    by_date = client.get(
        f"/api/v1/providers/{provider_profile.id}/slots",
        params={"date": target_day.isoformat()},
    )
    assert by_date.status_code == 200
    assert {item["id"] for item in by_date.json()} == {short_available.id, long_available.id}

    # 60 daqiqalik xizmat uchun faqat >= 60 daqiqalik slot chiqadi (BR-8)
    by_service = client.get(
        f"/api/v1/providers/{provider_profile.id}/slots",
        params={"date": target_day.isoformat(), "service_id": long_service.id},
    )
    assert by_service.status_code == 200
    assert [item["id"] for item in by_service.json()] == [long_available.id]
