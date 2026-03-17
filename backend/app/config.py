# backend/app/config.py

from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # Datenbank
    DATABASE_URL: str = "postgresql://bildungsplaner:sicheres_passwort_123@db:5432/bildungsplaner"

    # Auth
    SECRET_KEY: str = "dev-secret-key"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 480  # 8 Stunden
    ALGORITHM: str = "HS256"

    # CORS
    CORS_ORIGINS: str = "http://localhost:3000,http://localhost:5173"

    # App
    LOG_LEVEL: str = "info"
    BUNDESLAND: str = "NW"

    # Zeitraster Defaults
    STUNDEN_PRO_TAG: int = 10
    STUNDE_DAUER_MINUTEN: int = 45

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",")]

    class Config:
        env_file = ".env"


@lru_cache()
def get_settings() -> Settings:
    return Settings()