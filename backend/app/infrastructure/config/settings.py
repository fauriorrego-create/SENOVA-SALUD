from functools import lru_cache
from pathlib import Path
from typing import Any
from urllib.parse import quote

from pydantic import PrivateAttr
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_ENV_FILE = BACKEND_ROOT / ".env"


class Settings(BaseSettings):
    """Runtime settings loaded exclusively from environment variables."""

    app_name: str = "Sanova API"
    app_version: str = "0.1.0"
    app_env: str = "development"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    cors_origin_regex: str = ""
    database_url: str = ""
    db_host: str = ""
    db_port: int = 5432
    db_name: str = "postgres"
    db_user: str = ""
    db_password: str = ""
    db_pool_size: int = 5
    db_max_overflow: int = 5
    db_connect_timeout: int = 5
    db_ssl_mode: str = "require"
    model_path: str = ""
    supabase_url: str = ""
    supabase_storage_bucket: str = "sanova-models"
    supabase_storage_key: str = ""
    max_upload_size_mb: int = 10
    _explicit_empty_database_url: bool = PrivateAttr(default=False)

    def __init__(self, **values: Any) -> None:
        explicit_empty = "database_url" in values and not str(values["database_url"]).strip()
        super().__init__(**values)
        self._explicit_empty_database_url = explicit_empty
        if not self._explicit_empty_database_url and not self.database_url.strip():
            self._assemble_database_url()

    model_config = SettingsConfigDict(
        env_file=(str(DEFAULT_ENV_FILE), ".env"),
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    def _assemble_database_url(self) -> "Settings":
        """Build SQLAlchemy+Psycopg 3 DATABASE_URL from DB_* variables when DATABASE_URL is omitted."""
        if self._explicit_empty_database_url or self.database_url.strip():
            return self
        host = self.db_host.strip()
        user = self.db_user.strip()
        password = self.db_password
        name = self.db_name.strip() or "postgres"
        if host and user and password:
            encoded_user = quote(user, safe="")
            encoded_password = quote(password, safe="")
            ssl_mode = self.db_ssl_mode.strip()
            query = f"?sslmode={quote(ssl_mode, safe='')}" if ssl_mode else ""
            self.database_url = (
                f"postgresql+psycopg://{encoded_user}:{encoded_password}"
                f"@{host}:{self.db_port}/{quote(name, safe='')}{query}"
            )
        return self

    @property
    def is_production(self) -> bool:
        return self.app_env.strip().lower() == "production"

    @property
    def is_docs_enabled(self) -> bool:
        return not self.is_production

    @property
    def cors_origins_list(self) -> list[str]:
        raw_items = (
            self.cors_origins.replace(";", ",")
            .replace("\n", ",")
            .split(",")
        )
        normalized: list[str] = []
        seen: set[str] = set()
        for raw in raw_items:
            origin = raw.strip().strip('"').strip("'").rstrip("/")
            if origin and origin not in seen:
                seen.add(origin)
                normalized.append(origin)
        return normalized


@lru_cache
def get_settings() -> Settings:
    return Settings()
