from collections.abc import Callable

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.api.deps import get_current_provider, require_role
from app.core.exceptions import BusinessError
from app.core.security import create_refresh_token
from app.models.provider import ServiceProvider
from app.models.user import User, UserRole


def test_register_client_and_provider(client: TestClient) -> None:
    """Client va provider rollari bilan ro'yxatdan o'tishni tekshiradi."""
    client_payload = {
        "email": "NewClient@Example.com",
        "password": "StrongPass123",
        "full_name": "Dilshod Alimov",
        "phone_number": "+998901234567",
        "role": "client",
    }
    resp_client = client.post("/api/v1/auth/register", json=client_payload)
    assert resp_client.status_code == 201
    data_client = resp_client.json()
    assert data_client["email"] == "newclient@example.com"
    assert data_client["role"] == "client"
    assert data_client["telegram_linked"] is False
    assert "password" not in data_client
    assert "hashed_password" not in data_client

    provider_payload = {
        "email": "newprovider@example.com",
        "password": "StrongPass123",
        "full_name": "Sardor Usta",
        "phone_number": "+998907654321",
        "role": "provider",
    }
    resp_provider = client.post("/api/v1/auth/register", json=provider_payload)
    assert resp_provider.status_code == 201
    assert resp_provider.json()["role"] == "provider"


def test_register_admin_role_rejected(client: TestClient) -> None:
    """role='admin' bilan ro'yxatdan o'tish 422 qaytarishini tekshiradi."""
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "admin@example.com",
            "password": "StrongPass123",
            "full_name": "Admin User",
            "phone_number": "+998901234567",
            "role": "admin",
        },
    )
    assert response.status_code == 422


@pytest.mark.parametrize(
    ("password", "phone_number"),
    [
        ("short1", "+998901234567"),
        ("onlyletters", "+998901234567"),
        ("123456789", "+998901234567"),
        ("StrongPass123", "998901234567"),
        ("StrongPass123", "+9989012345"),
    ],
)
def test_register_validation_errors(
    client: TestClient,
    password: str,
    phone_number: str,
) -> None:
    """Parol va telefon raqami validatsiya xatolarini tekshiradi."""
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "valid@example.com",
            "password": password,
            "full_name": "Test User",
            "phone_number": phone_number,
            "role": "client",
        },
    )
    assert response.status_code == 422


def test_register_duplicate_email(client: TestClient, client_user: User) -> None:
    """Mavjud email bilan qayta ro'yxatdan o'tish 409 qaytarishini tekshiradi."""
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": client_user.email.upper(),
            "password": "StrongPass123",
            "full_name": "Another User",
            "phone_number": "+998909998877",
            "role": "client",
        },
    )
    assert response.status_code == 409
    assert response.json()["code"] == "email_exists"


def test_login_success_and_wrong_password(client: TestClient, client_user: User) -> None:
    """To'g'ri va noto'g'ri parol bilan login natijalarini tekshiradi."""
    ok_resp = client.post(
        "/api/v1/auth/login",
        data={"username": client_user.email, "password": "ClientPass123"},
    )
    assert ok_resp.status_code == 200
    tokens = ok_resp.json()
    assert "access_token" in tokens
    assert "refresh_token" in tokens
    assert tokens["token_type"] == "bearer"

    bad_resp = client.post(
        "/api/v1/auth/login",
        data={"username": client_user.email, "password": "WrongPassword1"},
    )
    assert bad_resp.status_code == 401
    assert bad_resp.json()["code"] == "invalid_credentials"


def test_me_requires_valid_access_token(
    client: TestClient,
    client_user: User,
    auth_headers: Callable[[User], dict[str, str]],
) -> None:
    """Tokensiz va yaroqsiz token bilan /me endpointi 401 qaytarishini tekshiradi."""
    assert client.get("/api/v1/auth/me").status_code == 401

    refresh_only = create_refresh_token(client_user.id)
    assert (
        client.get(
            "/api/v1/auth/me",
            headers={"Authorization": f"Bearer {refresh_only}"},
        ).status_code
        == 401
    )

    ok_resp = client.get("/api/v1/auth/me", headers=auth_headers(client_user))
    assert ok_resp.status_code == 200
    assert ok_resp.json()["email"] == client_user.email


def test_refresh_token_flow(
    client: TestClient,
    client_user: User,
    auth_headers: Callable[[User], dict[str, str]],
) -> None:
    """Refresh token bilan yangi access token olish va access tokenni rad etishni tekshiradi."""
    login_resp = client.post(
        "/api/v1/auth/login",
        data={"username": client_user.email, "password": "ClientPass123"},
    )
    refresh_token = login_resp.json()["refresh_token"]

    refresh_resp = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": refresh_token},
    )
    assert refresh_resp.status_code == 200
    new_access = refresh_resp.json()["access_token"]
    assert (
        client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {new_access}"}).status_code
        == 200
    )

    access_token = auth_headers(client_user)["Authorization"].split(" ", 1)[1]
    bad_refresh = client.post("/api/v1/auth/refresh", json={"refresh_token": access_token})
    assert bad_refresh.status_code == 401
    assert bad_refresh.json()["code"] == "invalid_token"


def test_update_me_preserves_role_and_email(
    client: TestClient,
    client_user: User,
    auth_headers: Callable[[User], dict[str, str]],
) -> None:
    """PATCH /auth/me ism va telefonni yangilashi, lekin role va emailni o'zgartirmasligini tekshiradi."""
    response = client.patch(
        "/api/v1/auth/me",
        headers=auth_headers(client_user),
        json={
            "full_name": "Yangilangan Ism",
            "phone_number": "+998912223344",
            "role": "provider",
            "email": "hacked@example.com",
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["full_name"] == "Yangilangan Ism"
    assert data["phone_number"] == "+998912223344"
    assert data["role"] == "client"
    assert data["email"] == client_user.email


def test_role_and_provider_dependencies(
    db: Session,
    client_user: User,
    provider_user: User,
) -> None:
    """require_role va get_current_provider dependency'larini tekshiradi."""
    provider_checker = require_role(UserRole.PROVIDER)
    with pytest.raises(HTTPException) as exc_info:
        provider_checker(client_user)
    assert exc_info.value.status_code == 403

    assert provider_checker(provider_user).id == provider_user.id

    with pytest.raises(BusinessError) as biz_exc:
        get_current_provider(user=provider_user, db=db)
    assert biz_exc.value.status_code == 400
    assert biz_exc.value.code == "profile_required"

    profile = ServiceProvider(
        user_id=provider_user.id,
        business_name="Test Biznes",
        category="other",
        description="Tavsif",
        address="Toshkent",
        phone_number="+998901112233",
    )
    db.add(profile)
    db.commit()
    db.refresh(profile)

    resolved = get_current_provider(user=provider_user, db=db)
    assert resolved.id == profile.id
