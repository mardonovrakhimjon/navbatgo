from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ServiceCreate(BaseModel):
    """Yangi xizmat qo'shish sxemasi."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "name": "Soch olish",
                "description": "Klassik yoki zamonaviy soch turmagi",
                "price": 80000,
                "duration_minutes": 30,
            }
        }
    )

    name: str = Field(min_length=2, max_length=150)
    description: str | None = Field(default=None, max_length=2000)
    price: int = Field(ge=0)
    duration_minutes: int = Field(ge=5, le=480)

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        """Xizmat nomidagi ortiqcha bo'shliqlarni tozalaydi."""
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError("Xizmat nomi kamida 2 ta belgidan iborat bo'lishi kerak.")
        return cleaned


class ServiceUpdate(BaseModel):
    """Xizmatni tahrirlash sxemasi."""

    name: str | None = Field(default=None, min_length=2, max_length=150)
    description: str | None = Field(default=None, max_length=2000)
    price: int | None = Field(default=None, ge=0)
    duration_minutes: int | None = Field(default=None, ge=5, le=480)
    is_active: bool | None = None

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str | None) -> str | None:
        """Xizmat nomidagi ortiqcha bo'shliqlarni tozalaydi."""
        if value is None:
            return None
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError("Xizmat nomi kamida 2 ta belgidan iborat bo'lishi kerak.")
        return cleaned


class ServiceRead(BaseModel):
    """Xizmat javob sxemasi."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    provider_id: int
    name: str
    description: str | None
    price: int
    duration_minutes: int
    is_active: bool
    created_at: datetime
