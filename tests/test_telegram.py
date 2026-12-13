from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from typing import Self

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.config import settings
from app.jobs.send_reminders import send_due_reminders
from app.models.appointment import Appointment, AppointmentStatus
from app.models.provider import ServiceProvider
from app.models.service import Service
from app.models.time_slot import SlotStatus, TimeSlot
from app.models.user import User
from app.notifications import messages, telegram


def test_telegram_link_and_confirm_with_secret(
    client: TestClient,
    db: Session,
    client_user: User,
    auth_headers: Callable[[User], dict[str, str]],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Telegram bog'lash havolasi va X-Bot-Secret bilan tasdiqlashni tekshiradi."""
    monkeypatch.setattr(settings, "BOT_API_SECRET", "super-secret-bot-key")
    monkeypatch.setattr(settings, "TELEGRAM_BOT_USERNAME", "NavbatGoTestBot")

    link_resp = client.post("/api/v1/telegram/link", headers=auth_headers(client_user))
    assert link_resp.status_code == 200
    link_url = link_resp.json()["link"]
    assert link_url.startswith("https://t.me/NavbatGoTestBot?start=")
    token = link_url.split("?start=", 1)[1]

    # Noto'g'ri yoki yo'q X-Bot-Secret -> 401
    no_secret = client.post(
        "/api/v1/telegram/confirm",
        json={"token": token, "chat_id": 123456789},
    )
    assert no_secret.status_code == 401

    wrong_secret = client.post(
        "/api/v1/telegram/confirm",
        headers={"X-Bot-Secret": "wrong-secret"},
        json={"token": token, "chat_id": 123456789},
    )
    assert wrong_secret.status_code == 401

    # To'g'ri secret -> 200 va token tozalanadi
    ok_confirm = client.post(
        "/api/v1/telegram/confirm",
        headers={"X-Bot-Secret": "super-secret-bot-key"},
        json={"token": token, "chat_id": 123456789},
    )
    assert ok_confirm.status_code == 200
    assert ok_confirm.json()["status"] == "ok"

    me_resp = client.get("/api/v1/auth/me", headers=auth_headers(client_user))
    assert me_resp.status_code == 200
    assert me_resp.json()["telegram_linked"] is True

    # Qayta ishlatilgan token -> 404
    reuse_resp = client.post(
        "/api/v1/telegram/confirm",
        headers={"X-Bot-Secret": "super-secret-bot-key"},
        json={"token": token, "chat_id": 123456789},
    )
    assert reuse_resp.status_code == 404


def test_telegram_error_does_not_break_booking(
    client: TestClient,
    db: Session,
    client_user: User,
    provider_user: User,
    provider_profile: ServiceProvider,
    service: Service,
    available_slot: TimeSlot,
    auth_headers: Callable[[User], dict[str, str]],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Telegram yuborishda xatolik bo'lsa ham navbat band qilish muvaffaqiyatli tugashini tekshiradi."""
    provider_user.telegram_chat_id = 987654321
    db.commit()

    class FailingHttpxClient:
        def __init__(self, *args: object, **kwargs: object) -> None:
            pass

        def __enter__(self) -> Self:
            return self

        def __exit__(self, *args: object) -> None:
            return None

        def post(self, *args: object, **kwargs: object) -> None:
            raise RuntimeError("Telegram API unavailable")

    class NonClosingSession:
        def __init__(self, wrapped: Session) -> None:
            self._wrapped = wrapped

        def scalar(self, *args: object, **kwargs: object) -> object:
            return self._wrapped.scalar(*args, **kwargs)

        def close(self) -> None:
            return None

    monkeypatch.setattr(settings, "TELEGRAM_BOT_TOKEN", "dummy-token")
    monkeypatch.setattr(telegram.httpx, "Client", FailingHttpxClient)
    monkeypatch.setattr(telegram, "SessionLocal", lambda: NonClosingSession(db))

    assert telegram.send_telegram_message(987654321, "Salom") is False

    resp = client.post(
        "/api/v1/appointments",
        headers=auth_headers(client_user),
        json={"service_id": service.id, "time_slot_id": available_slot.id},
    )
    assert resp.status_code == 201
    assert resp.json()["status"] == "pending"


def test_message_formatters_and_send_reminders_job(
    db: Session,
    client_user: User,
    provider_profile: ServiceProvider,
    service: Service,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Eslatma skripti faqat confirmed navbatlarga va faqat bir marta yuborishini tekshiradi."""
    client_user.telegram_chat_id = 111222333
    db.flush()

    now_utc = datetime.now(UTC)

    # 1. Mos keladigan navbat: confirmed, 60 daqiqadan keyin, reminder_sent=False
    due_slot = TimeSlot(
        provider_id=provider_profile.id,
        start_at=now_utc + timedelta(minutes=60),
        end_at=now_utc + timedelta(minutes=90),
        status=SlotStatus.BOOKED,
    )
    # 2. Pending navbat (yuborilmasligi kerak)
    pending_slot = TimeSlot(
        provider_id=provider_profile.id,
        start_at=now_utc + timedelta(minutes=50),
        end_at=now_utc + timedelta(minutes=80),
        status=SlotStatus.BOOKED,
    )
    # 3. Juda uzoqdagi confirmed navbat (5 soatdan keyin -> yuborilmasligi kerak)
    far_slot = TimeSlot(
        provider_id=provider_profile.id,
        start_at=now_utc + timedelta(hours=5),
        end_at=now_utc + timedelta(hours=5, minutes=30),
        status=SlotStatus.BOOKED,
    )
    db.add_all([due_slot, pending_slot, far_slot])
    db.flush()

    due_appt = Appointment(
        client_id=client_user.id,
        provider_id=provider_profile.id,
        service_id=service.id,
        time_slot_id=due_slot.id,
        service_name=service.name,
        price=service.price,
        status=AppointmentStatus.CONFIRMED,
        reminder_sent=False,
        note="Tezroq",
    )
    pending_appt = Appointment(
        client_id=client_user.id,
        provider_id=provider_profile.id,
        service_id=service.id,
        time_slot_id=pending_slot.id,
        service_name=service.name,
        price=service.price,
        status=AppointmentStatus.PENDING,
        reminder_sent=False,
    )
    far_appt = Appointment(
        client_id=client_user.id,
        provider_id=provider_profile.id,
        service_id=service.id,
        time_slot_id=far_slot.id,
        service_name=service.name,
        price=service.price,
        status=AppointmentStatus.CONFIRMED,
        reminder_sent=False,
    )
    db.add_all([due_appt, pending_appt, far_appt])
    db.commit()
    db.refresh(due_appt)

    # Formatlash funksiyalarini ham tekshiramiz
    assert "Yangi navbat" in messages.format_new_appointment(due_appt)
    assert "tasdiqlandi" in messages.format_confirmed_appointment(due_appt)
    assert "bekor qilindi" in messages.format_cancelled_appointment(due_appt)
    assert "Eslatma" in messages.format_appointment_reminder(due_appt)

    sent_messages: list[tuple[int, str]] = []

    def fake_send(chat_id: int, text: str) -> bool:
        sent_messages.append((chat_id, text))
        return True

    monkeypatch.setattr("app.jobs.send_reminders.send_telegram_message", fake_send)

    first_run = send_due_reminders(db=db)
    assert first_run == 1
    assert len(sent_messages) == 1
    assert sent_messages[0][0] == 111222333

    db.refresh(due_appt)
    db.refresh(pending_appt)
    db.refresh(far_appt)
    assert due_appt.reminder_sent is True
    assert pending_appt.reminder_sent is False
    assert far_appt.reminder_sent is False

    # Ikkinchi marta ishga tushirganda qayta yuborilmasligi kerak
    second_run = send_due_reminders(db=db)
    assert second_run == 0
    assert len(sent_messages) == 1
