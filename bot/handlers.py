from aiogram import Router
from aiogram.filters import CommandObject, CommandStart
from aiogram.types import Message

from bot.api_client import confirm_telegram_link

router = Router()


@router.message(CommandStart())
async def handle_start(message: Message, command: CommandObject) -> None:
    """`/start <TOKEN>` buyrug'i orqali foydalanuvchi Telegram hisobini bog'laydi."""
    token = (command.args or "").strip()
    if not token:
        await message.answer(
            "Assalomu alaykum! NavbatGo hisobingizni bog'lash uchun saytdagi "
            "\"Telegramni ulash\" havolasi orqali kiring.",
        )
        return

    _, reply_text = await confirm_telegram_link(token=token, chat_id=message.chat.id)
    await message.answer(reply_text)
