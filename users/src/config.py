"""Configuración del servicio users."""
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "users"
    debug: bool = False
    kafka_bootstrap_servers: str = "localhost:9092"
    kafka_topic_users: str = "users.events"
    database_url: str = "sqlite+aiosqlite:///./users.db"
    jwt_secret: str = "change-me-in-production"
    jwt_expiry_sec: int = 86400  # 24h
    sentry_dsn: str | None = None
    log_json: bool = False

    class Config:
        env_prefix = "USERS_"
        env_file = ".env"


settings = Settings()
