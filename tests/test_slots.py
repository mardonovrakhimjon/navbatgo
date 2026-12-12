from collections.abc import Callable
from datetime import UTC, date, datetime, timedelta
from zoneinfo import ZoneInfo

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.provider import ServiceProvider
from app.models.time_slot import SlotStatus, TimeSlot
from app.models.user import User


def _next_monday() -> date:
    """Kelajakdagi keyingi dushanba sanasini qaytaradi."""
    today = datetime.now(ZoneInfo(settings.TIMEZONE)).date()
    days_ahead = (7 - today.weekday()) % 7
    if days_ahead == 0:
        days_ahead = 7
    return today + timedelta(days=days_ahead)


def _setup_working_week(client: TestClient, headers: dict[str, str]) -> None:
    """Dushanba–Juma 09:00–12:00, Shanba–Yakshanba dam olish kuni qilib saqlaydi."""
    days = []
    for weekday in range(7):
        if weekday in (5, 6):
            days.append(
                {
                    "weekday": weekday,
                    "start_time": None,
                    "end_time": None,
                    "is_day_off": True,
                },
            )
        else:
            days.append(
                {
                    "weekday": weekday,
                    "start_time": "09:00",
                    "end_time": "12:00",
                    "is_day_off": False,
                },
            )
    resp = client.put("/api/v1/provider/working-hours", headers=headers, json={"days": days})
    assert resp.status_code == 200


def test_generate_slots_idempotent_and_skips_days_off(
    client: TestClient,
    provider_user: User,
    provider_profile: ServiceProvider,
    auth_headers: Callable[[User], dict[str, str]],
) -> None:
    """Generatsiya ish vaqti bo'yicha to'g'ri sonli slot yaratishi, dam olish kunini o'tkazishi va idempotentligini tekshiradi."""
    headers = auth_headers(provider_user)
    _setup_working_week(client, headers)

    monday = _next_monday()
    sunday = monday + timedelta(days=6)

    # 5 ish kuni * (3 soat = 180 daq / 30 daq = 6 ta slot) = 30 ta slot; Shanba-Yakshanba dam olish
    first_resp = client.post(
        "/api/v1/provider/slots/generate",
        headers=headers,
        json={
            "date_from": monday.isoformat(),
            "date_to": sunday.isoformat(),
            "slot_minutes": 30,
        },
    )
    assert first_resp.status_code == 201
    assert first_resp.json() == {"created": 30, "skipped": 0}

    # Qayta chaqirish takroriy slot yaratmasligi kerak
    second_resp = client.post(
        "/api/v1/provider/slots/generate",
        headers=headers,
        json={
            "date_from": monday.isoformat(),
            "date_to": sunday.isoformat(),
            "slot_minutes": 30,
        },
    )
    assert second_resp.status_code == 201
    assert second_resp.json() == {"created": 0, "skipped": 30}

    # Shanba va yakshanbada slot yaratilmaganini tekshiramiz
    saturday = monday + timedelta(days=5)
    weekend_slots = client.get(
        "/api/v1/provider/slots",
        headers=headers,
        params={"date_from": saturday.isoformat(), "date_to": sunday.isoformat()},
    )
    assert weekend_slots.status_code == 200
    assert weekend_slots.json() == []


def test_generate_slots_validation_limits(
    client: TestClient,
    provider_user: User,
    provider_profile: ServiceProvider,
    auth_headers: Callable[[User], dict[str, str]],
) -> None:
    """30 kundan katta oraliq va noto'g'ri slot_minutes 422 qaytarishini tekshiradi."""
    headers = auth_headers(provider_user)
    monday = _next_monday()

    too_long = client.post(
        "/api/v1/provider/slots/generate",
        headers=headers,
        json={
            "date_from": monday.isoformat(),
            "date_to": (monday + timedelta(days=31)).isoformat(),
            "slot_minutes": 30,
        },
    )
    assert too_long.status_code == 422

    bad_minutes = client.post(
        "/api/v1/provider/slots/generate",
        headers=headers,
        json={
            "date_from": monday.isoformat(),
            "date_to": monday.isoformat(),
            "slot_minutes": 10,
        },
    )
    assert bad_minutes.status_code == 422


def test_manual_slot_overlap_and_past_rejected(
    client: TestClient,
    provider_user: User,
    provider_profile: ServiceProvider,
    auth_headers: Callable[[User], dict[str, str]],
) -> None:
    """O'tgan va kesishadigan slot qo'lda yaratilmasligini tekshiradi (BR-13)."""
    headers = auth_headers(provider_user)
    tz = ZoneInfo(settings.TIMEZONE)

    past_start = datetime.now(tz) - timedelta(hours=2)
    past_resp = client.post(
        "/api/v1/provider/slots",
        headers=headers,
        json={
            "start_at": past_start.isoformat(),
            "end_at": (past_start + timedelta(minutes=30)).isoformat(),
        },
    )
    assert past_resp.status_code == 400
    assert past_resp.json()["code"] == "slot_in_past"

    monday = _next_monday()
    start_at = datetime.combine(monday, datetime.min.time(), tzinfo=tz).replace(hour=10)
    end_at = start_at + timedelta(minutes=60)

    ok_resp = client.post(
        "/api/v1/provider/slots",
        headers=headers,
        json={"start_at": start_at.isoformat(), "end_at": end_at.isoformat()},
    )
    assert ok_resp.status_code == 201

    overlap_resp = client.post(
        "/api/v1/provider/slots",
        headers=headers,
        json={
            "start_at": (start_at + timedelta(minutes=30)).isoformat(),
            "end_at": (end_at + timedelta(minutes=30)).isoformat(),
        },
    )
    assert overlap_resp.status_code == 409
    assert overlap_resp.json()["code"] == "slot_overlap"

    # Ketma-ket (11:00-11:30) slot kesishmaydi -> 201
    adjacent_resp = client.post(
        "/api/v1/provider/slots",
        headers=headers,
        json={
            "start_at": end_at.isoformat(),
            "end_at": (end_at + timedelta(minutes=30)).isoformat(),
        },
    )
    assert adjacent_resp.status_code == 201


def test_block_unblock_and_delete_slot_rules(
    client: TestClient,
    db: Session,
    provider_user: User,
    provider_profile: ServiceProvider,
    available_slot: TimeSlot,
    auth_headers: Callable[[User], dict[str, str]],
) -> None:
    """Slotni bloklash/ochish, o'chirish va booked slotga taqiqni (BR-14) tekshiradi."""
    headers = auth_headers(provider_user)

    block_resp = client.patch(
        f"/api/v1/provider/slots/{available_slot.id}",
        headers=headers,
        json={"status": "blocked"},
    )
    assert block_resp.status_code == 200
    assert block_resp.json()["status"] == "blocked"

    unblock_resp = client.patch(
        f"/api/v1/provider/slots/{available_slot.id}",
        headers=headers,
        json={"status": "available"},
    )
    assert unblock_resp.status_code == 200
    assert unblock_resp.json()["status"] == "available"

    # booked slotni bloklab ham, o'chirib ham bo'lmaydi
    booked_start = datetime.now(UTC) + timedelta(days=3)
    booked_slot = TimeSlot(
        provider_id=provider_profile.id,
        start_at=booked_start,
        end_at=booked_start + timedelta(minutes=30),
        status=SlotStatus.BOOKED,
    )
    db.add(booked_slot)
    db.commit()
    db.refresh(booked_slot)

    assert (
        client.patch(
            f"/api/v1/provider/slots/{booked_slot.id}",
            headers=headers,
            json={"status": "blocked"},
        ).status_code
        == 409
    )
    del_booked = client.delete(f"/api/v1/provider/slots/{booked_slot.id}", headers=headers)
    assert del_booked.status_code == 409
    assert del_booked.json()["code"] == "slot_booked"

    del_ok = client.delete(f"/api/v1/provider/slots/{available_slot.id}", headers=headers)
    assert del_ok.status_code == 204
