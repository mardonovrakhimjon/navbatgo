import re
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.models.user import UserRole

UZ_PHONE_REGEX = re.compile(r"^\+998\d{9}$")


def _validate_uz_phone(value: str) -> str:
    """O'zbekiston telefon raqami formatini (+998XXXXXXXXX) tekshiradi."""
    cleaned = value.strip()
    if not UZ_PHONE_REGEX.match(cleaned):
        raise ValueError("Telefon raqami +998XXXXXXXXX formatida bo'lishi kerak.")
    return cleaned


class UserCreate(BaseModel):
    """Ro'yxatdan o'tish uchun kiruvchi sxema."""

    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    full_name: str = Field(min_length=2, max_length=150)
    phone_number: str
    role: UserRole

    @field_validator("full_name")
    @classmethod
    def validate_full_name(cls, value: str) -> str:
        """Ism-familiyadagi ortiqcha bo'shliqlarni tozalaydi."""
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError("Ism kamida 2 ta belgidan iborat bo'lishi kerak.")
        return cleaned

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str) -> str:
        """Parolda kamida bitta harf va bitta raqam borligini tekshiradi."""
        if not any(ch.isalpha() for ch in value) or not any(ch.isdigit() for ch in value):
            raise ValueError("Parol kamida bitta harf va bitta raqamdan iborat bo'lishi kerak.")
        return value

    @field_validator("phone_number")
    @classmethod
    def validate_phone(cls, value: str) -> str:
        """Telefon raqamini tekshiradi."""
        return _validate_uz_phone(value)


class UserUpdate(BaseModel):
    """Foydalanuvchi profilini tahrirlash sxemasi (email va role o'zgartirilmaydi)."""

    full_name: str | None = Field(default=None, min_length=2, max_length=150)
    phone_number: str | None = None

    @field_validator("full_name")
    @classmethod
    def validate_full_name(cls, value: str | None) -> str | None:
        """Ism-familiyadagi ortiqcha bo'shliqlarni tozalaydi."""
        if value is None:
            return None
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError("Ism kamida 2 ta belgidan iborat bo'lishi kerak.")
        return cleaned

    @field_validator("phone_number")
    @classmethod
    def validate_phone(cls, value: str | None) -> str | None:
        """Telefon raqamini tekshiradi."""
        if value is None:
            return None
        return _validate_uz_phone(value)


class UserRead(BaseModel):
    """Foydalanuvchi profilini qaytarish sxemasi (parolsiz)."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    full_name: str
    phone_number: str
    role: UserRole
    telegram_linked: bool
    created_at: datetime
