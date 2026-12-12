from datetime import UTC, datetime
from enum import StrEnum
from typing import TYPE_CHECKING

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy import Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.appointment import Appointment
    from app.models.provider import ServiceProvider


class SlotStatus(StrEnum):
    """Vaqt sloti holatlari."""

    AVAILABLE = "available"
    BOOKED = "booked"
    BLOCKED = "blocked"


class TimeSlot(Base):
    """Aniq sanadagi vaqt oralig'i (slot)."""

    __tablename__ = "time_slots"
    __table_args__ = (
        CheckConstraint("end_at > start_at", name="ck_time_slots_end_after_start"),
        UniqueConstraint("provider_id", "start_at", name="uq_time_slots_provider_start"),
        Index("ix_time_slots_provider_start", "provider_id", "start_at"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    provider_id: Mapped[int] = mapped_column(
        ForeignKey("service_providers.id", ondelete="CASCADE"),
        nullable=False,
    )
    start_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    end_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    status: Mapped[SlotStatus] = mapped_column(
        SAEnum(SlotStatus, name="slot_status", values_callable=lambda e: [m.value for m in e]),
        default=SlotStatus.AVAILABLE,
        server_default=text("'available'"),
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        server_default=func.now(),
        nullable=False,
    )

    provider: Mapped["ServiceProvider"] = relationship(back_populates="time_slots")
    appointments: Mapped[list["Appointment"]] = relationship(back_populates="time_slot")
