import re
from typing import Generic, TypeVar

from pydantic import BaseModel, ConfigDict

T = TypeVar("T")
UZ_PHONE_REGEX = re.compile(r"^\+998\d{9}$")


def validate_uz_phone(value: str) -> str:
    """O'zbekiston telefon raqami formatini (+998XXXXXXXXX) tekshiradi."""
    cleaned = value.strip()
    if not UZ_PHONE_REGEX.match(cleaned):
        raise ValueError("Telefon raqami +998XXXXXXXXX formatida bo'lishi kerak.")
    return cleaned


class Page(BaseModel, Generic[T]):
    """Barcha ro'yxat endpointlari uchun yagona pagination javob sxemasi."""

    items: list[T]
    total: int
    page: int
    size: int
    pages: int


class ErrorResponse(BaseModel):
    """Biznes va HTTP xatolar uchun yagona javob sxemasi."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "detail": "Bu vaqt allaqachon band qilingan.",
                "code": "slot_not_available",
            }
        }
    )

    detail: str
    code: str


class HealthResponse(BaseModel):
    """Servis holatini tekshirish endpointi javobi."""

    status: str
