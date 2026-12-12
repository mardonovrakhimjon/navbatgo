from datetime import UTC, datetime
from enum import StrEnum
from typing import TYPE_CHECKING

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    func,
    text,
)
from sqlalchemy import Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.provider import ServiceProvider
    from app.models.service import Service
    from app.models.time_slot import TimeSlot
    from app.models.user import User


class AppointmentStatus(StrEnum):
    """Navbat holatlari."""

    PENDING = "pending"
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"
    COMPLETED = "completed"


class CancelledBy(StrEnum):
    """Navbatni bekor qilgan tomon."""

    CLIENT = "client"
    PROVIDER = "provider"


class Appointment(Base):
    """Mijoz tomonidan band qilingan navbat."""

    __tablename__ = "appointments"
    __table_args__ = (
        Index(
            "uq_active_appointment_per_slot",
            "time_slot_id",
            unique=True,
            postgresql_where=text("status IN ('pending', 'confirmed')"),
        ),
        CheckConstraint("price >= 0", name="ck_appointments_price_non_negative"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    client_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        index=True,
        nullable=False,
    )
    provider_id: Mapped[int] = mapped_column(
        ForeignKey("service_providers.id", ondelete="RESTRICT"),
        index=True,
        nullable=False,
    )
    service_id: Mapped[int] = mapped_column(
        ForeignKey("services.id", ondelete="RESTRICT"),
        index=True,
        nullable=False,
    )
    time_slot_id: Mapped[int] = mapped_column(
        ForeignKey("time_slots.id", ondelete="RESTRICT"),
        index=True,
        nullable=False,
    )
    service_name: Mapped[str] = mapped_column(String(150), nullable=False)
    price: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[AppointmentStatus] = mapped_column(
        SAEnum(
            AppointmentStatus,
            name="appointment_status",
            values_callable=lambda e: [m.value for m in e],
        ),
        default=AppointmentStatus.PENDING,
        server_default=text("'pending'"),
        nullable=False,
    )
    note: Mapped[str | None] = mapped_column(Text, nullable=True)
    cancelled_by: Mapped[CancelledBy | None] = mapped_column(
        SAEnum(
            CancelledBy,
            name="cancelled_by",
            values_callable=lambda e: [m.value for m in e],
        ),
        nullable=True,
    )
    cancel_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    reminder_sent: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        server_default=text("false"),
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        server_default=func.now(),
        nullable=False,
    )
    confirmed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    cancelled_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    client: Mapped["User"] = relationship(back_populates="appointments")
    provider: Mapped["ServiceProvider"] = relationship(back_populates="appointments")
    service: Mapped["Service"] = relationship(back_populates="appointments")
    time_slot: Mapped["TimeSlot"] = relationship(back_populates="appointments")

    @property
    def start_at(self) -> datetime:
        """Bog'langan slotning boshlanish vaqtini qaytaradi."""
        return self.time_slot.start_at

    @property
    def end_at(self) -> datetime:
        """Bog'langan slotning tugash vaqtini qaytaradi."""
        return self.time_slot.end_at
