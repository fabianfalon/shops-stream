"""Configuración del servicio orders."""
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "orders"
    debug: bool = False
    kafka_bootstrap_servers: str = "localhost:9092"
    kafka_topic_orders: str = "orders.events"
    kafka_topic_users: str = "users.events"
    kafka_topic_inventory: str = "inventory.events"
    jwt_secret: str = "change-me-in-production"
    sentry_dsn: str | None = None
    log_json: bool = False

    class Config:
        env_prefix = "ORDERS_"
        env_file = ".env"


settings = Settings()
