from datetime import timedelta

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf8",
        env_ignore_empty=True,
        env_prefix="YAADI_",
        extra="ignore",
    )

    # Database
    database_url: SecretStr = SecretStr("sqlite+aiosqlite:///./yaadi.db")
    database_echo: bool = False
    database_auto_create: bool = False

    # Auth
    signup_disabled: bool = False
    require_email_verification: bool = False
    session_absolute_ttl: timedelta = timedelta(days=30)
    session_idle_ttl: timedelta = timedelta(days=90)
    session_touch_interval: timedelta = timedelta(hours=1)
