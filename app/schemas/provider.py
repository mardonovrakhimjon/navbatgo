from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models.provider import ProviderCategory
from app.schemas.common import validate_uz_phone


class ProviderCreate(BaseModel):
    """Provider profilini yaratish sxemasi."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "business_name": "Barber Aziz",
                "category": "barbershop",
                "description": "Erkaklar sartaroshxonasi. 10 yillik tajriba.",
                "address": "Toshkent, Chilonzor 9-kvartal, 12-uy",
                "phone_number": "+998901112233",
            }
        }
    )

    business_name: str = Field(min_length=2, max_length=150)
    category: ProviderCategory
    description: str | None = Field(default=None, max_length=2000)
    address: str = Field(min_length=2, max_length=255)
    phone_number: str

    @field_validator("business_name", "address")
    @classmethod
    def validate_non_empty_text(cls, value: str) -> str:
        """Matndagi ortiqcha bo'shliqlarni tozalaydi va minimal uzunlikni tekshiradi."""
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError("Maydon kamida 2 ta belgidan iborat bo'lishi kerak.")
        return cleaned

    @field_validator("phone_number")
    @classmethod
    def validate_phone(cls, value: str) -> str:
        """Biznes telefon raqamini tekshiradi."""
        return validate_uz_phone(value)


class ProviderUpdate(BaseModel):
    """Provider profilini tahrirlash sxemasi."""

    business_name: str | None = Field(default=None, min_length=2, max_length=150)
    category: ProviderCategory | None = None
    description: str | None = Field(default=None, max_length=2000)
    address: str | None = Field(default=None, min_length=2, max_length=255)
    phone_number: str | None = None
    is_active: bool | None = None

    @field_validator("business_name", "address")
    @classmethod
    def validate_non_empty_text(cls, value: str | None) -> str | None:
        """Matndagi ortiqcha bo'shliqlarni tozalaydi va minimal uzunlikni tekshiradi."""
        if value is None:
            return None
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError("Maydon kamida 2 ta belgidan iborat bo'lishi kerak.")
        return cleaned

    @field_validator("phone_number")
    @classmethod
    def validate_phone(cls, value: str | None) -> str | None:
        """Biznes telefon raqamini tekshiradi."""
        if value is None:
            return None
        return validate_uz_phone(value)


class ProviderRead(BaseModel):
    """Provider profili javob sxemasi."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    business_name: str
    category: ProviderCategory
    description: str | None
    address: str
    phone_number: str
    is_active: bool
    created_at: datetime


class ProviderSummaryRead(BaseModel):
    """Navbat javoblarida ko'rsatiladigan qisqacha provider ma'lumoti."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    business_name: str
    address: str
    phone_number: str
