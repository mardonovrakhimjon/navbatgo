from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Ilova sozlamalari (.env orqali yuklanadi)."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    APP_NAME: str = "NavbatGo"
    DEBUG: bool = True
    TIMEZONE: str = "Asia/Tashkent"

    DATABASE_URL: str = "postgresql+psycopg://navbatgo:navbatgo@localhost:5432/navbatgo"
    TEST_DATABASE_URL: str = "postgresql+psycopg://navbatgo:navbatgo@localhost:5432/navbatgo_test"

    JWT_SECRET_KEY: str = "change-me-to-long-random-string"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    CORS_ORIGINS: str = "http://localhost:3000,http://localhost:5173"

    TELEGRAM_BOT_TOKEN: str = ""
    TELEGRAM_BOT_USERNAME: str = "NavbatGoBot"
    BOT_API_SECRET: str = ""
    BACKEND_API_URL: str = "http://localhost:8000/api/v1"

    REMINDER_MINUTES_BEFORE: int = 120

    @property
    def cors_origins_list(self) -> list[str]:
        """Vergul bilan ajratilgan CORS manzillarini ro'yxatga aylantiradi."""
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]


settings = Settings()
