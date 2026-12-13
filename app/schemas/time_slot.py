from datetime import date, datetime
from typing import Literal
from zoneinfo import ZoneInfo

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.core.config import settings
from app.models.time_slot import SlotStatus


def _ensure_tz(value: datetime) -> datetime:
    """Timezone ko'rsatilmagan datetime ga loyiha timezone'ini biriktiradi."""
    if value.tzinfo is None:
        return value.replace(tzinfo=ZoneInfo(settings.TIMEZONE))
    return value


class TimeSlotCreate(BaseModel):
    """Qo'lda bitta slot yaratish sxemasi."""

    start_at: datetime
    end_at: datetime

    @field_validator("start_at", "end_at")
    @classmethod
    def ensure_timezone_aware(cls, value: datetime) -> datetime:
        """Datetime timezone-aware ekanligini ta'minlaydi."""
        return _ensure_tz(value)

    @model_validator(mode="after")
    def validate_range(self) -> "TimeSlotCreate":
        """end_at start_at dan katta ekanligini tekshiradi."""
        if self.end_at <= self.start_at:
            raise ValueError("end_at start_at dan katta bo'lishi kerak.")
        return self


class TimeSlotGenerateRequest(BaseModel):
    """Ish vaqti asosida slotlar generatsiyasi so'rovi sxemasi."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "date_from": "2026-12-07",
                "date_to": "2026-12-13",
                "slot_minutes": 30,
            }
        }
    )

    date_from: date
    date_to: date
    slot_minutes: int = Field(ge=15, le=240)

    @model_validator(mode="after")
    def validate_dates(self) -> "TimeSlotGenerateRequest":
        """Sana oralig'i to'g'riligini va 30 kundan oshmasligini tekshiradi."""
        if self.date_to < self.date_from:
            raise ValueError("date_to date_from dan kichik bo'lishi mumkin emas.")
        if (self.date_to - self.date_from).days > 30:
            raise ValueError("Generatsiya oralig'i 30 kundan oshmasligi kerak.")
        return self


class TimeSlotGenerateResponse(BaseModel):
    """Slot generatsiyasi natijasi sxemasi."""

    created: int
    skipped: int


class TimeSlotUpdate(BaseModel):
    """Slot holatini bloklash yoki blokdan chiqarish sxemasi."""

    status: Literal[SlotStatus.AVAILABLE, SlotStatus.BLOCKED]


class TimeSlotRead(BaseModel):
    """Provider uchun slot javob sxemasi."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    provider_id: int
    start_at: datetime
    end_at: datetime
    status: SlotStatus
    created_at: datetime


class TimeSlotPublicRead(BaseModel):
    """Mijozlar katalogida ko'rinadigan bo'sh slot javob sxemasi."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    start_at: datetime
    end_at: datetime
