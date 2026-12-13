from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models.appointment import AppointmentStatus, CancelledBy
from app.schemas.provider import ProviderSummaryRead


class AppointmentCreate(BaseModel):
    """Mijoz tomonidan navbat band qilish so'rovi sxemasi."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "service_id": 5,
                "time_slot_id": 104,
                "note": "Soqolni ham to'g'rilab bersangiz",
            }
        }
    )

    service_id: int
    time_slot_id: int
    note: str | None = Field(default=None, max_length=500)

    @field_validator("note")
    @classmethod
    def clean_note(cls, value: str | None) -> str | None:
        """Izohdagi ortiqcha bo'shliqlarni tozalaydi."""
        if value is None:
            return None
        cleaned = value.strip()
        return cleaned or None


class AppointmentCancelClient(BaseModel):
    """Mijoz tomonidan navbatni bekor qilish sxemasi (sabab ixtiyoriy)."""

    reason: str | None = Field(default=None, max_length=500)

    @field_validator("reason")
    @classmethod
    def clean_reason(cls, value: str | None) -> str | None:
        """Bekor qilish sababidagi ortiqcha bo'shliqlarni tozalaydi."""
        if value is None:
            return None
        cleaned = value.strip()
        return cleaned or None


class AppointmentCancelProvider(BaseModel):
    """Provider tomonidan navbatni bekor qilish sxemasi (sabab majburiy, 3..500)."""

    reason: str = Field(min_length=3, max_length=500)

    @field_validator("reason")
    @classmethod
    def validate_reason(cls, value: str) -> str:
        """Sabab kamida 3 ta belgidan iborat bo'lishini tekshiradi."""
        cleaned = value.strip()
        if len(cleaned) < 3:
            raise ValueError("Bekor qilish sababi kamida 3 ta belgidan iborat bo'lishi kerak.")
        return cleaned


class ClientSummaryRead(BaseModel):
    """Provider ko'radigan mijoz qisqacha ma'lumoti."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    phone_number: str


class AppointmentRead(BaseModel):
    """Navbat javob sxemasi."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    status: AppointmentStatus
    service_id: int
    time_slot_id: int
    service_name: str
    price: int
    note: str | None
    start_at: datetime
    end_at: datetime
    provider: ProviderSummaryRead
    cancelled_by: CancelledBy | None
    cancel_reason: str | None
    created_at: datetime
    confirmed_at: datetime | None
    cancelled_at: datetime | None


class AppointmentDetailRead(AppointmentRead):
    """Mijoz ma'lumotini ham o'z ichiga olgan batafsil navbat javob sxemasi."""

    client: ClientSummaryRead
