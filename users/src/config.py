"""Configuración del servicio users."""
from typing import Literal

from pydantic_settings import BaseSettings

# Backend de persistencia: "memory" (dev/tests), luego "postgres" | "mongo"
RepositoryBackend = Literal["memory", "postgres", "mongo"]


class Settings(BaseSettings):
    app_name: str = "users"
    debug: bool = False
    kafka_bootstrap_servers: str = "localhost:9092"
    kafka_topic_users: str = "users.events"
    repository_backend: RepositoryBackend = "memory"
    database_url: str = "sqlite+aiosqlite:///./users.db"
    # RS256: path a la clave privada (o contenido PEM por env). Emisor de tokens.
    jwt_private_key_path: str = "shared/auth/keys/jwt_private.pem"
    jwt_expiry_sec: int = 86400  # 24h
    sentry_dsn: str | None = None
    log_json: bool = False

    class Config:
        env_prefix = "USERS_"
        env_file = ".env"


settings = Settings()
