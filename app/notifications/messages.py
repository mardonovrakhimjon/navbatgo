from datetime import datetime
from zoneinfo import ZoneInfo

from app.core.config import settings
from app.models.appointment import Appointment

UZ_MONTHS = {
    1: "yanvar",
    2: "fevral",
    3: "mart",
    4: "aprel",
    5: "may",
    6: "iyun",
    7: "iyul",
    8: "avgust",
    9: "sentabr",
    10: "oktabr",
    11: "noyabr",
    12: "dekabr",
}


def _to_local(dt: datetime) -> datetime:
    """Datetime qiymatini loyiha timezone'iga o'giradi."""
    return dt.astimezone(ZoneInfo(settings.TIMEZONE))


def _format_date_uz(dt: datetime) -> str:
    """Sanani '7-dekabr' ko'rinishida formatlaydi."""
    local_dt = _to_local(dt)
    return f"{local_dt.day}-{UZ_MONTHS[local_dt.month]}"


def _format_price(price: int) -> str:
    """Narxni '80 000 so'm' ko'rinishida formatlaydi."""
    return f"{price:,}".replace(",", " ") + " so'm"


def format_new_appointment(appointment: Appointment) -> str:
    """T1: Provider'ga yangi navbat haqida xabar matnini tuzadi."""
    start_local = _to_local(appointment.start_at)
    end_local = _to_local(appointment.end_at)
    lines = [
        "🆕 Yangi navbat — tasdiqlash kutilmoqda",
        "",
        f"👤 {appointment.client.full_name} ({appointment.client.phone_number})",
        f"✂️ {appointment.service_name} — {_format_price(appointment.price)}",
        f"🗓 {_format_date_uz(appointment.start_at)}, {start_local:%H:%M}–{end_local:%H:%M}",
    ]
    if appointment.note:
        lines.append(f'📝 "{appointment.note}"')
    return "\n".join(lines)


def format_confirmed_appointment(appointment: Appointment) -> str:
    """T2: Mijozga navbat tasdiqlangani haqida xabar matnini tuzadi."""
    start_local = _to_local(appointment.start_at)
    return "\n".join(
        [
            "✅ Navbatingiz tasdiqlandi!",
            "",
            f"🏪 {appointment.provider.business_name}",
            f"✂️ {appointment.service_name} — {_format_price(appointment.price)}",
            f"🗓 {_format_date_uz(appointment.start_at)}, {start_local:%H:%M}",
            f"📍 {appointment.provider.address}",
            f"📞 {appointment.provider.phone_number}",
        ],
    )


def format_cancelled_appointment(appointment: Appointment) -> str:
    """T3: Qarshi tomonga navbat bekor qilingani haqida xabar matnini tuzadi."""
    start_local = _to_local(appointment.start_at)
    lines = [
        "❌ Navbat bekor qilindi",
        "",
        f"🏪 {appointment.provider.business_name}",
        f"👤 {appointment.client.full_name}",
        f"🗓 {_format_date_uz(appointment.start_at)}, {start_local:%H:%M}",
    ]
    if appointment.cancel_reason:
        lines.append(f"💬 Sabab: {appointment.cancel_reason}")
    return "\n".join(lines)


def format_appointment_reminder(appointment: Appointment) -> str:
    """T4: Mijozga uchrashuvdan oldin eslatma matnini tuzadi."""
    start_local = _to_local(appointment.start_at)
    return "\n".join(
        [
            "⏰ Eslatma!",
            "",
            "Yaqinlashib kelayotgan uchrashuvingiz bor:",
            f"🏪 {appointment.provider.business_name}",
            f"✂️ {appointment.service_name}",
            f"🗓 {_format_date_uz(appointment.start_at)}, {start_local:%H:%M}",
            f"📍 {appointment.provider.address}",
        ],
    )
