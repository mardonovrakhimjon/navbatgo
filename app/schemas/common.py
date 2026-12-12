from typing import Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class Page(BaseModel, Generic[T]):
    """Barcha ro'yxat endpointlari uchun yagona pagination javob sxemasi."""

    items: list[T]
    total: int
    page: int
    size: int
    pages: int


class ErrorResponse(BaseModel):
    """Biznes va HTTP xatolar uchun yagona javob sxemasi."""

    detail: str
    code: str


class HealthResponse(BaseModel):
    """Servis holatini tekshirish endpointi javobi."""

    status: str
