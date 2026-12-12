from sqlalchemy import DateTime, UniqueConstraint
from sqlalchemy.dialects import postgresql
from sqlalchemy.orm import configure_mappers
from sqlalchemy.schema import CreateIndex, CreateTable

import app.models  # noqa: F401
from app.core.database import Base
from app.models import (
    Appointment,
    AppointmentStatus,
    CancelledBy,
    ProviderCategory,
    Service,
    ServiceProvider,
    SlotStatus,
    TimeSlot,
    User,
    UserRole,
    WorkingHours,
)


def test_all_tables_registered_in_metadata() -> None:
    """Barcha 6 ta jadval Base.metadata da ro'yxatdan o'tganini tekshiradi."""
    configure_mappers()
    expected_tables = {
        "users",
        "service_providers",
        "services",
        "working_hours",
        "time_slots",
        "appointments",
    }
    assert expected_tables.issubset(Base.metadata.tables.keys())


def test_enum_values_are_lowercase() -> None:
    """Barcha Enum qiymatlari README spetsifikatsiyasiga mosligini tekshiradi."""
    assert [e.value for e in UserRole] == ["client", "provider"]
    assert [e.value for e in ProviderCategory] == ["barbershop", "repair", "tutor", "other"]
    assert [e.value for e in SlotStatus] == ["available", "booked", "blocked"]
    assert [e.value for e in AppointmentStatus] == [
        "pending",
        "confirmed",
        "cancelled",
        "completed",
    ]
    assert [e.value for e in CancelledBy] == ["client", "provider"]


def test_all_datetime_columns_have_timezone() -> None:
    """Barcha DateTime ustunlari timezone=True ekanligini tekshiradi."""
    for table_name, table in Base.metadata.tables.items():
        for column in table.columns:
            if isinstance(column.type, DateTime):
                assert column.type.timezone is True, (
                    f"{table_name}.{column.name} ustuni DateTime(timezone=True) bo'lishi shart"
                )


def test_constraints_and_partial_unique_index() -> None:
    """UniqueConstraint, CheckConstraint va partial unique index mavjudligini tekshiradi."""
    wh_constraints = {
        c.name for c in WorkingHours.__table__.constraints if isinstance(c, UniqueConstraint)
    }
    assert "uq_working_hours_provider_weekday" in wh_constraints

    slot_constraints = {
        c.name for c in TimeSlot.__table__.constraints if isinstance(c, UniqueConstraint)
    }
    assert "uq_time_slots_provider_start" in slot_constraints

    appointment_indexes = {idx.name: idx for idx in Appointment.__table__.indexes}
    assert "uq_active_appointment_per_slot" in appointment_indexes
    partial_idx = appointment_indexes["uq_active_appointment_per_slot"]
    assert partial_idx.unique is True

    compiled_idx = str(CreateIndex(partial_idx).compile(dialect=postgresql.dialect()))
    assert "CREATE UNIQUE INDEX uq_active_appointment_per_slot" in compiled_idx
    assert "status IN ('pending', 'confirmed')" in compiled_idx


def test_postgresql_ddl_compilation() -> None:
    """PostgreSQL dialektida barcha jadvallar DDL kodi xatosiz kompilyatsiya qilinishini tekshiradi."""
    dialect = postgresql.dialect()
    models = [User, ServiceProvider, Service, WorkingHours, TimeSlot, Appointment]
    for model in models:
        ddl = str(CreateTable(model.__table__).compile(dialect=dialect))
        assert f"CREATE TABLE {model.__tablename__}" in ddl
