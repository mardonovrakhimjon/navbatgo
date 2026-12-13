import httpx

from app.core.config import settings


async def confirm_telegram_link(token: str, chat_id: int) -> tuple[bool, str]:
    """Backend API ga `/telegram/confirm` so'rovini yuboradi."""
    url = f"{settings.BACKEND_API_URL.rstrip('/')}/telegram/confirm"
    headers = {"X-Bot-Secret": settings.BOT_API_SECRET}
    payload = {"token": token, "chat_id": chat_id}

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(url, json=payload, headers=headers)
        if response.status_code == 200:
            return True, "✅ Hisobingiz bog'landi! Endi navbatlaringiz haqida xabar olasiz."
        data = response.json()
        return False, str(data.get("detail", "Bog'lashda xatolik yuz berdi."))
    except (httpx.HTTPError, ValueError):
        return False, "Server bilan bog'lanishda xatolik yuz berdi. Keyinroq urinib ko'ring."
