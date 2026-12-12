from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import settings


class Base(DeclarativeBase):
    """Barcha SQLAlchemy modellari uchun bazaviy klass."""


engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
)


def get_db() -> Generator[Session, None, None]:
    """Har bir HTTP so'rov uchun DB sessiyasini taqdim etadi."""
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()
