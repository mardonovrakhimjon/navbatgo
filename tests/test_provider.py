from collections.abc import Callable
from datetime import UTC, datetime, timedelta

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models.appointment import Appointment, AppointmentStatus
from app.models.provider import ProviderCategory, ServiceProvider
from app.models.service import Service
from app.models.time_slot import SlotStatus, TimeSlot
from app.models.user import User, UserRole


def _build_week_payload(*, invalid_time: bool = False) -> dict:
    """7 kunlik ish vaqti so'rovini tuzadi."""
    days = []
    for weekday in range(7):
        if weekday == 6:
            days.append(
                {
                    "weekday": weekday,
                    "start_time": None,
                    "end_time": None,
                    "is_day_off": True,
                },
            )
        elif weekday == 0 and invalid_time:
            days.append(
                {
                    "weekday": weekday,
                    "start_time": "18:00",
                    "end_time": "09:00",
                    "is_day_off": False,
                },
            )
        else:
            days.append(
                {
                    "weekday": weekday,
                    "start_time": "09:00",
                    "end_time": "18:00",
                    "is_day_off": False,
                },
            )
    return {"days": days}


def test_provider_profile_create_conflict_and_update(
    client: TestClient,
    provider_user: User,
    auth_headers: Callable[[User], dict[str, str]],
) -> None:
    """Profil bir marta yaratiladi, ikkinchisi 409 qaytaradi va PATCH yangilaydi."""
    headers = auth_headers(provider_user)

    assert client.get("/api/v1/provider/profile", headers=headers).status_code == 400

    payload = {
        "business_name": "Barber Aziz",
        "category": "barbershop",
        "description": "Erkaklar sartaroshxonasi.",
        "address": "Toshkent, Chilonzor 9-kvartal",
        "phone_number": "+998901112233",
    }
    create_resp = client.post("/api/v1/provider/profile", headers=headers, json=payload)
    assert create_resp.status_code == 201
    assert create_resp.json()["business_name"] == "Barber Aziz"

    second_resp = client.post("/api/v1/provider/profile", headers=headers, json=payload)
    assert second_resp.status_code == 409
    assert second_resp.json()["code"] == "profile_exists"

    patch_resp = client.patch(
        "/api/v1/provider/profile",
        headers=headers,
        json={"business_name": "Barber Aziz Pro", "is_active": False},
    )
    assert patch_resp.status_code == 200
    assert patch_resp.json()["business_name"] == "Barber Aziz Pro"
    assert patch_resp.json()["is_active"] is False


def test_client_forbidden_and_profile_required_for_services(
    client: TestClient,
    client_user: User,
    provider_user: User,
    auth_headers: Callable[[User], dict[str, str]],
) -> None:
    """Client 403 oladi, profilsiz provider xizmat qo'sha olmaydi (400)."""
    client_resp = client.post(
        "/api/v1/provider/services",
        headers=auth_headers(client_user),
        json={"name": "Soch olish", "price": 50000, "duration_minutes": 30},
    )
    assert client_resp.status_code == 403

    provider_resp = client.post(
        "/api/v1/provider/services",
        headers=auth_headers(provider_user),
        json={"name": "Soch olish", "price": 50000, "duration_minutes": 30},
    )
    assert provider_resp.status_code == 400
    assert provider_resp.json()["code"] == "profile_required"


def test_provider_services_crud_and_ownership(
    client: TestClient,
    db: Session,
    provider_user: User,
    provider_profile: ServiceProvider,
    service: Service,
    auth_headers: Callable[[User], dict[str, str]],
) -> None:
    """Provider xizmatlari CRUD, begona xizmatga 404 va navbati bor xizmatga 409."""
    headers = auth_headers(provider_user)

    create_resp = client.post(
        "/api/v1/provider/services",
        headers=headers,
        json={"name": "Soqol olish", "price": 40000, "duration_minutes": 20},
    )
    assert create_resp.status_code == 201
    new_service_id = create_resp.json()["id"]

    patch_resp = client.patch(
        f"/api/v1/provider/services/{new_service_id}",
        headers=headers,
        json={"price": 45000, "is_active": False},
    )
    assert patch_resp.status_code == 200
    assert patch_resp.json()["price"] == 45000
    assert patch_resp.json()["is_active"] is False

    list_resp = client.get("/api/v1/provider/services", headers=headers)
    assert list_resp.status_code == 200
    assert len(list_resp.json()) == 2

    # Boshqa provider bu xizmatni tahrirlay olmaydi -> 404
    other_user = User(
        email="other_provider@example.com",
        hashed_password=hash_password("OtherPass123"),
        full_name="Boshqa Usta",
        phone_number="+998905556677",
        role=UserRole.PROVIDER,
    )
    db.add(other_user)
    db.flush()
    other_profile = ServiceProvider(
        user_id=other_user.id,
        business_name="Other Studio",
        category=ProviderCategory.REPAIR,
        description="Ta'mirlash",
        address="Samarqand",
        phone_number="+998905556677",
    )
    db.add(other_profile)
    db.commit()

    forbidden_patch = client.patch(
        f"/api/v1/provider/services/{service.id}",
        headers=auth_headers(other_user),
        json={"price": 1000},
    )
    assert forbidden_patch.status_code == 404

    # Navbati yo'q xizmat o'chiriladi -> 204
    del_ok = client.delete(f"/api/v1/provider/services/{new_service_id}", headers=headers)
    assert del_ok.status_code == 204

    # Navbati bor xizmatni o'chirib bo'lmaydi -> 409 (BR-15)
    client_account = User(
        email="buyer@example.com",
        hashed_password=hash_password("BuyerPass123"),
        full_name="Mijoz",
        phone_number="+998901010101",
        role=UserRole.CLIENT,
    )
    db.add(client_account)
    db.flush()
    start_at = datetime.now(UTC) + timedelta(days=2)
    slot = TimeSlot(
        provider_id=provider_profile.id,
        start_at=start_at,
        end_at=start_at + timedelta(minutes=30),
        status=SlotStatus.BOOKED,
    )
    db.add(slot)
    db.flush()
    db.add(
        Appointment(
            client_id=client_account.id,
            provider_id=provider_profile.id,
            service_id=service.id,
            time_slot_id=slot.id,
            service_name=service.name,
            price=service.price,
            status=AppointmentStatus.PENDING,
        ),
    )
    db.commit()

    del_conflict = client.delete(f"/api/v1/provider/services/{service.id}", headers=headers)
    assert del_conflict.status_code == 409
    assert del_conflict.json()["code"] == "service_has_appointments"


def test_working_hours_put_get_and_validation(
    client: TestClient,
    provider_user: User,
    provider_profile: ServiceProvider,
    auth_headers: Callable[[User], dict[str, str]],
) -> None:
    """Ish vaqtini saqlash, olish va end_time <= start_time validatsiyasini tekshiradi."""
    headers = auth_headers(provider_user)

    bad_resp = client.put(
        "/api/v1/provider/working-hours",
        headers=headers,
        json=_build_week_payload(invalid_time=True),
    )
    assert bad_resp.status_code == 422

    ok_resp = client.put(
        "/api/v1/provider/working-hours",
        headers=headers,
        json=_build_week_payload(),
    )
    assert ok_resp.status_code == 200
    data = ok_resp.json()
    assert len(data) == 7
    assert data[6]["is_day_off"] is True
    assert data[6]["start_time"] is None

    get_resp = client.get("/api/v1/provider/working-hours", headers=headers)
    assert get_resp.status_code == 200
    assert len(get_resp.json()) == 7
