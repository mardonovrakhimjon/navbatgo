import asyncio
import logging

from aiogram import Bot, Dispatcher

from app.core.config import settings
from bot.handlers import router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)


async def run_bot() -> None:
    """NavbatGo Telegram botini polling rejimida ishga tushiradi."""
    if not settings.TELEGRAM_BOT_TOKEN:
        raise RuntimeError("TELEGRAM_BOT_TOKEN .env faylida sozlanmagan.")

    bot = Bot(token=settings.TELEGRAM_BOT_TOKEN)
    dp = Dispatcher()
    dp.include_router(router)
    await dp.start_polling(bot)


def main() -> None:
    """Bot entry point."""
    asyncio.run(run_bot())


if __name__ == "__main__":
    main()
