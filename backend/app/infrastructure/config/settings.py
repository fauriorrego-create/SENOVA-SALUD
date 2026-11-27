from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_ENV_FILE = BACKEND_ROOT / ".env"


class Settings(BaseSettings):
    """Runtime settings loaded exclusively from environment variables."""

    app_name: str = "Sanova API"
    app_version: str = "0.1.0"
    app_env: str = "development"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    database_url: str = ""
    db_pool_size: int = 5
    db_max_overflow: int = 5
    db_connect_timeout: int = 5
    db_ssl_mode: str = "require"
    model_path: str = ""
    supabase_url: str = ""
    supabase_storage_bucket: str = "sanova-models"
    supabase_storage_key: str = ""
    max_upload_size_mb: int = 10

    model_config = SettingsConfigDict(
        env_file=(str(DEFAULT_ENV_FILE), ".env"),
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @property
    def is_production(self) -> bool:
        return self.app_env.strip().lower() == "production"

    @property
    def is_docs_enabled(self) -> bool:
        return not self.is_production

    @property
    def cors_origins_list(self) -> list[str]:
        return [
            origin.strip()
            for origin in self.cors_origins.split(",")
            if origin.strip()
        ]


@lru_cache
def get_settings() -> Settings:
    return Settings()
