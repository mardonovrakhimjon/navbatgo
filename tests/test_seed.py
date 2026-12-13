from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.jobs.seed import seed_database
from app.models.provider import ServiceProvider
from app.models.service import Service
from app.models.time_slot import TimeSlot
from app.models.user import User, UserRole


def test_seed_database_creates_sample_data_idempotently(db: Session) -> None:
    """Seed skripti 3 ta provider, xizmatlar, slotlar va 5 ta mijozni idempotent yaratishini tekshiradi."""
    first = seed_database(db)
    assert first["providers_created"] == 3
    assert first["clients_created"] == 5
    assert first["slots_created"] > 0

    assert db.scalar(select(func.count(ServiceProvider.id))) == 3
    assert db.scalar(select(func.count(Service.id))) == 9
    assert db.scalar(select(func.count(User.id)).where(User.role == UserRole.CLIENT)) == 5
    slots_count = db.scalar(select(func.count(TimeSlot.id)))
    assert slots_count == first["slots_created"]

    second = seed_database(db)
    assert second == {"providers_created": 0, "clients_created": 0, "slots_created": 0}
