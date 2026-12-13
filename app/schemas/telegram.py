from pydantic import BaseModel


class TelegramLinkResponse(BaseModel):
    """Telegram botni bog'lash havolasi javob sxemasi."""

    link: str


class TelegramConfirmRequest(BaseModel):
    """Bot tomonidan Telegram chat_id ni tasdiqlash so'rovi sxemasi."""

    token: str
    chat_id: int


class TelegramConfirmResponse(BaseModel):
    """Telegram hisobini bog'lash tasdiq javob sxemasi."""

    status: str
    message: str
