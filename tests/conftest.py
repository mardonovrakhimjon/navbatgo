from collections.abc import Callable, Generator
from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

import app.models
from app.core.config import settings
from app.core.database import Base, get_db
from app.core.security import create_access_token, hash_password
from app.main import app
from app.models.provider import ProviderCategory, ServiceProvider
from app.models.service import Service
from app.models.time_slot import SlotStatus, TimeSlot
from app.models.user import User, UserRole

test_engine = create_engine(settings.TEST_DATABASE_URL, pool_pre_ping=True)


@pytest.fixture(scope="session", autouse=True)
def setup_test_database() -> Generator[None, None, None]:
    """Test bazasida jadvallarni sessiya boshida yaratadi va oxirida tozalaydi."""
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)
    yield
    Base.metadata.drop_all(bind=test_engine)


@pytest.fixture
def db() -> Generator[Session, None, None]:
    """Har bir test uchun alohida tranzaksiya va SAVEPOINT yaratib, oxirida rollback qiladi."""
    connection = test_engine.connect()
    transaction = connection.begin()
    session = Session(bind=connection, join_transaction_mode="create_savepoint")
    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()


@pytest.fixture
def client(db: Session) -> Generator[TestClient, None, None]:
    """get_db dependency'sini test sessiyasiga almashtirilgan TestClient qaytaradi."""

    def override_get_db() -> Generator[Session, None, None]:
        yield db

    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()


@pytest.fixture
def client_user(db: Session) -> User:
    """Test uchun tayyor client foydalanuvchisi."""
    user = User(
        email="client@example.com",
        hashed_password=hash_password("ClientPass123"),
        full_name="Aziz Karimov",
        phone_number="+998901234567",
        role=UserRole.CLIENT,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture
def provider_user(db: Session) -> User:
    """Test uchun tayyor provider foydalanuvchisi."""
    user = User(
        email="provider@example.com",
        hashed_password=hash_password("ProviderPass123"),
        full_name="Usta Bekzod",
        phone_number="+998901112233",
        role=UserRole.PROVIDER,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture
def provider_profile(db: Session, provider_user: User) -> ServiceProvider:
    """Test uchun tayyor provider biznes profili."""
    profile = ServiceProvider(
        user_id=provider_user.id,
        business_name="Barber Bekzod",
        category=ProviderCategory.BARBERSHOP,
        description="Erkaklar sartaroshxonasi",
        address="Toshkent, Chilonzor 9-kvartal",
        phone_number="+998901112233",
    )
    db.add(profile)
    db.commit()
    db.refresh(profile)
    return profile


@pytest.fixture
def service(db: Session, provider_profile: ServiceProvider) -> Service:
    """Test uchun tayyor faol xizmat."""
    item = Service(
        provider_id=provider_profile.id,
        name="Soch olish",
        description="Klassik soch turmagi",
        price=80000,
        duration_minutes=30,
        is_active=True,
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@pytest.fixture
def available_slot(db: Session, provider_profile: ServiceProvider) -> TimeSlot:
    """Test uchun kelajakdagi bo'sh vaqt sloti."""
    start_at = (datetime.now(UTC) + timedelta(days=1)).replace(minute=0, second=0, microsecond=0)
    slot = TimeSlot(
        provider_id=provider_profile.id,
        start_at=start_at,
        end_at=start_at + timedelta(minutes=30),
        status=SlotStatus.AVAILABLE,
    )
    db.add(slot)
    db.commit()
    db.refresh(slot)
    return slot


@pytest.fixture
def auth_headers() -> Callable[[User], dict[str, str]]:
    """Berilgan foydalanuvchi uchun Authorization Bearer header yaratuvchi fabrika."""

    def _make_headers(user: User) -> dict[str, str]:
        token = create_access_token(
            subject=user.id,
            extra_claims={"role": user.role.value},
        )
        return {"Authorization": f"Bearer {token}"}

    return _make_headers
