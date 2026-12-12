from collections.abc import Callable
from datetime import UTC, datetime, timedelta

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models.provider import ProviderCategory, ServiceProvider
from app.models.service import Service
from app.models.time_slot import SlotStatus, TimeSlot
from app.models.user import User, UserRole


def _make_client(db: Session, email: str) -> User:
    """Test uchun qo'shimcha client foydalanuvchisi yaratadi."""
    user = User(
        email=email,
        hashed_password=hash_password("ClientPass123"),
        full_name="Ikkinchi Mijoz",
        phone_number="+998909876543",
        role=UserRole.CLIENT,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def test_booking_success_conflict_catalog_and_price_snapshot(
    client: TestClient,
    db: Session,
    client_user: User,
    provider_user: User,
    provider_profile: ServiceProvider,
    service: Service,
    available_slot: TimeSlot,
    auth_headers: Callable[[User], dict[str, str]],
) -> None:
    """Band qilish, slot booked bo'lishi, ikkinchi urinishda 409, katalogdan yo'qolish va narx nusxalanishini tekshiradi."""
    client_headers = auth_headers(client_user)

    book_resp = client.post(
        "/api/v1/appointments",
        headers=client_headers,
        json={
            "service_id": service.id,
            "time_slot_id": available_slot.id,
            "note": "Iltimos vaqtida qabul qiling",
        },
    )
    assert book_resp.status_code == 201
    booking = book_resp.json()
    assert booking["status"] == "pending"
    assert booking["service_name"] == service.name
    assert booking["price"] == service.price
    assert booking["provider"]["id"] == provider_profile.id

    db.refresh(available_slot)
    assert available_slot.status == SlotStatus.BOOKED

    # Ikkinchi mijoz ayni slotni band qila olmaydi -> 409
    second_client = _make_client(db, "second_client@example.com")
    conflict_resp = client.post(
        "/api/v1/appointments",
        headers=auth_headers(second_client),
        json={"service_id": service.id, "time_slot_id": available_slot.id},
    )
    assert conflict_resp.status_code == 409
    assert conflict_resp.json()["code"] == "slot_not_available"

    # Band qilingan slot ochiq katalogda ko'rinmaydi (BR-4)
    open_slots = client.get(f"/api/v1/providers/{provider_profile.id}/slots")
    assert open_slots.status_code == 200
    assert all(s["id"] != available_slot.id for s in open_slots.json())

    # Xizmat narxi va nomi o'zgarsa ham mavjud navbatdagi nusxa saqlanadi (BR-12)
    client.patch(
        f"/api/v1/provider/services/{service.id}",
        headers=auth_headers(provider_user),
        json={"name": "VIP Soch olish", "price": 200000},
    )
    my_detail = client.get(f"/api/v1/appointments/{booking['id']}", headers=client_headers)
    assert my_detail.status_code == 200
    assert my_detail.json()["service_name"] == "Soch olish"
    assert my_detail.json()["price"] == 80000


def test_booking_business_rules_past_inactive_mismatch_and_duration(
    client: TestClient,
    db: Session,
    client_user: User,
    provider_profile: ServiceProvider,
    service: Service,
    available_slot: TimeSlot,
    auth_headers: Callable[[User], dict[str, str]],
) -> None:
    """BR-6, BR-7, BR-8, BR-9 biznes qoidalarini tekshiradi."""
    headers = auth_headers(client_user)

    # O'tgan slot (BR-6)
    past_start = datetime.now(UTC) - timedelta(hours=1)
    past_slot = TimeSlot(
        provider_id=provider_profile.id,
        start_at=past_start,
        end_at=past_start + timedelta(minutes=30),
        status=SlotStatus.AVAILABLE,
    )
    db.add(past_slot)

    # Nofaol xizmat (BR-9)
    inactive_service = Service(
        provider_id=provider_profile.id,
        name="Nofaol xizmat",
        price=50000,
        duration_minutes=30,
        is_active=False,
    )
    db.add(inactive_service)

    # Davomiyligi slotdan katta xizmat (BR-8)
    long_service = Service(
        provider_id=provider_profile.id,
        name="Uzoq xizmat",
        price=120000,
        duration_minutes=60,
        is_active=True,
    )
    db.add(long_service)

    # Boshqa provider va uning xizmati (BR-7)
    other_prov_user = User(
        email="other_prov_book@example.com",
        hashed_password=hash_password("Pass12345"),
        full_name="Boshqa Provider",
        phone_number="+998901230000",
        role=UserRole.PROVIDER,
    )
    db.add(other_prov_user)
    db.flush()
    other_prov = ServiceProvider(
        user_id=other_prov_user.id,
        business_name="Other Salon",
        category=ProviderCategory.OTHER,
        address="Buxoro",
        phone_number="+998901230000",
    )
    db.add(other_prov)
    db.flush()
    other_service = Service(
        provider_id=other_prov.id,
        name="Begona xizmat",
        price=40000,
        duration_minutes=30,
        is_active=True,
    )
    db.add(other_service)
    db.commit()

    past_resp = client.post(
        "/api/v1/appointments",
        headers=headers,
        json={"service_id": service.id, "time_slot_id": past_slot.id},
    )
    assert past_resp.status_code == 400
    assert past_resp.json()["code"] == "slot_in_past"

    inactive_resp = client.post(
        "/api/v1/appointments",
        headers=headers,
        json={"service_id": inactive_service.id, "time_slot_id": available_slot.id},
    )
    assert inactive_resp.status_code == 400
    assert inactive_resp.json()["code"] == "service_inactive"

    mismatch_resp = client.post(
        "/api/v1/appointments",
        headers=headers,
        json={"service_id": other_service.id, "time_slot_id": available_slot.id},
    )
    assert mismatch_resp.status_code == 400
    assert mismatch_resp.json()["code"] == "slot_service_mismatch"

    too_long_resp = client.post(
        "/api/v1/appointments",
        headers=headers,
        json={"service_id": long_service.id, "time_slot_id": available_slot.id},
    )
    assert too_long_resp.status_code == 400
    assert too_long_resp.json()["code"] == "service_too_long"


def test_appointment_lifecycle_confirm_cancel_history_and_rebook(
    client: TestClient,
    db: Session,
    client_user: User,
    provider_user: User,
    provider_profile: ServiceProvider,
    service: Service,
    available_slot: TimeSlot,
    auth_headers: Callable[[User], dict[str, str]],
) -> None:
    """Tasdiqlash, bekor qilish, tarixda saqlash (BR-5), slot ozod bo'lishi (BR-10) va qayta band qilishni tekshiradi."""
    client_headers = auth_headers(client_user)
    provider_headers = auth_headers(provider_user)

    # 1. Band qilish -> pending
    appt = client.post(
        "/api/v1/appointments",
        headers=client_headers,
        json={"service_id": service.id, "time_slot_id": available_slot.id},
    ).json()

    # Provider ro'yxatida ko'rinadi
    prov_list = client.get("/api/v1/provider/appointments", headers=provider_headers)
    assert prov_list.status_code == 200
    assert len(prov_list.json()) == 1

    # 2. Provider tasdiqlaydi -> confirmed
    confirm_resp = client.post(
        f"/api/v1/provider/appointments/{appt['id']}/confirm",
        headers=provider_headers,
    )
    assert confirm_resp.status_code == 200
    assert confirm_resp.json()["status"] == "confirmed"
    assert confirm_resp.json()["confirmed_at"] is not None

    # 3. Mijoz bekor qiladi -> cancelled, slot available ga qaytadi
    cancel_resp = client.post(
        f"/api/v1/appointments/{appt['id']}/cancel",
        headers=client_headers,
        json={"reason": "Rejam o'zgardi"},
    )
    assert cancel_resp.status_code == 200
    assert cancel_resp.json()["status"] == "cancelled"
    assert cancel_resp.json()["cancelled_by"] == "client"

    db.refresh(available_slot)
    assert available_slot.status == SlotStatus.AVAILABLE

    # 4. Cancelled navbatni tasdiqlab bo'lmaydi -> 409 (BR-11)
    reconfirm = client.post(
        f"/api/v1/provider/appointments/{appt['id']}/confirm",
        headers=provider_headers,
    )
    assert reconfirm.status_code == 409
    assert reconfirm.json()["code"] == "invalid_status_transition"

    # 5. Tarixda qoladi (BR-5)
    history = client.get(
        "/api/v1/appointments/my",
        headers=client_headers,
        params={"status": "cancelled"},
    )
    assert history.status_code == 200
    assert history.json()["total"] == 1

    # 6. Boshqa mijoz o'sha slotni qayta band qila oladi
    second_client = _make_client(db, "rebooker@example.com")
    rebook_resp = client.post(
        "/api/v1/appointments",
        headers=auth_headers(second_client),
        json={"service_id": service.id, "time_slot_id": available_slot.id},
    )
    assert rebook_resp.status_code == 201
    second_appt_id = rebook_resp.json()["id"]

    # Provider sababsiz bekor qila olmaydi -> 422, sabab bilan -> 200
    bad_prov_cancel = client.post(
        f"/api/v1/provider/appointments/{second_appt_id}/cancel",
        headers=provider_headers,
        json={"reason": "yo"},
    )
    assert bad_prov_cancel.status_code == 422

    ok_prov_cancel = client.post(
        f"/api/v1/provider/appointments/{second_appt_id}/cancel",
        headers=provider_headers,
        json={"reason": "Kasal bo'lib qoldim"},
    )
    assert ok_prov_cancel.status_code == 200
    assert ok_prov_cancel.json()["cancelled_by"] == "provider"
