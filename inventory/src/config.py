"""Configuración del servicio inventory."""
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "inventory"
    debug: bool = False
    kafka_bootstrap_servers: str = "localhost:9092"
    kafka_topic_inventory: str = "inventory.events"
    kafka_topic_orders: str = "orders.events"
    sentry_dsn: str | None = None
    log_json: bool = False

    class Config:
        env_prefix = "INVENTORY_"
        env_file = ".env"


settings = Settings()
