from collections.abc import Callable

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models.provider import ProviderCategory, ServiceProvider
from app.models.service import Service
from app.models.time_slot import TimeSlot
from app.models.user import User, UserRole


def test_role_based_access_for_appointments_and_provider_routes(
    client: TestClient,
    client_user: User,
    provider_user: User,
    provider_profile: ServiceProvider,
    service: Service,
    available_slot: TimeSlot,
    auth_headers: Callable[[User], dict[str, str]],
) -> None:
    """Mehmon (401), provider mijoz endpointida (403) va client provider endpointida (403) tekshiruvi."""
    # Mehmon
    assert client.post("/api/v1/appointments", json={}).status_code == 401
    assert client.get("/api/v1/appointments/my").status_code == 401
    assert client.get("/api/v1/provider/appointments").status_code == 401

    # Provider navbat band qila olmaydi -> 403
    prov_book = client.post(
        "/api/v1/appointments",
        headers=auth_headers(provider_user),
        json={"service_id": service.id, "time_slot_id": available_slot.id},
    )
    assert prov_book.status_code == 403

    # Client provider navbatlarini ko'ra olmaydi -> 403
    assert (
        client.get(
            "/api/v1/provider/appointments",
            headers=auth_headers(client_user),
        ).status_code
        == 403
    )


def test_ownership_isolation_for_clients_and_providers(
    client: TestClient,
    db: Session,
    client_user: User,
    provider_profile: ServiceProvider,
    service: Service,
    available_slot: TimeSlot,
    auth_headers: Callable[[User], dict[str, str]],
) -> None:
    """Begona navbatni ko'rish, bekor qilish va tasdiqlash 404 qaytarishini tekshiradi (BR-2, BR-3)."""
    appt = client.post(
        "/api/v1/appointments",
        headers=auth_headers(client_user),
        json={"service_id": service.id, "time_slot_id": available_slot.id},
    ).json()
    appt_id = appt["id"]

    other_client = User(
        email="other_client_perm@example.com",
        hashed_password=hash_password("ClientPass123"),
        full_name="Begona Mijoz",
        phone_number="+998903334455",
        role=UserRole.CLIENT,
    )
    other_provider_user = User(
        email="other_prov_perm@example.com",
        hashed_password=hash_password("ProviderPass123"),
        full_name="Begona Provider",
        phone_number="+998906667788",
        role=UserRole.PROVIDER,
    )
    db.add_all([other_client, other_provider_user])
    db.flush()
    db.add(
        ServiceProvider(
            user_id=other_provider_user.id,
            business_name="Begona Studio",
            category=ProviderCategory.OTHER,
            address="Toshkent",
            phone_number="+998906667788",
        ),
    )
    db.commit()

    # Boshqa mijoz ko'ra olmaydi va bekor qila olmaydi -> 404
    assert (
        client.get(
            f"/api/v1/appointments/{appt_id}",
            headers=auth_headers(other_client),
        ).status_code
        == 404
    )
    assert (
        client.post(
            f"/api/v1/appointments/{appt_id}/cancel",
            headers=auth_headers(other_client),
        ).status_code
        == 404
    )

    # Boshqa provider tasdiqlay olmaydi va bekor qila olmaydi -> 404
    assert (
        client.post(
            f"/api/v1/provider/appointments/{appt_id}/confirm",
            headers=auth_headers(other_provider_user),
        ).status_code
        == 404
    )
    assert (
        client.post(
            f"/api/v1/provider/appointments/{appt_id}/cancel",
            headers=auth_headers(other_provider_user),
            json={"reason": "Begona bekor qilish"},
        ).status_code
        == 404
    )
