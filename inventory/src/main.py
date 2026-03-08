"""Punto de entrada del servicio inventory."""
import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest

from shared.kafka import KafkaClient
from shared.middleware import RequestIDMiddleware
from shared.observability import (
    ObservabilityMiddleware,
    configure_observability,
    get_logger,
    REGISTRY,
)
from src.api.routes import router
from src.config import settings
from src.infrastructure.kafka_consumer import create_inventory_event_consumer
from src.infrastructure.repositories import InMemoryProductRepository

if settings.sentry_dsn:
    import sentry_sdk
    from sentry_sdk.integrations.fastapi import FastApiIntegration
    sentry_sdk.init(
        dsn=settings.sentry_dsn,
        environment=settings.app_name,
        traces_sample_rate=0.1,
        integrations=[FastApiIntegration()],
    )

configure_observability(
    service_name=settings.app_name,
    log_level="INFO",
    json_logs=settings.log_json,
)
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    repo = InMemoryProductRepository()
    app.state.product_repository = repo
    consumer_task = None
    try:
        kafka_client = KafkaClient(bootstrap_servers=settings.kafka_bootstrap_servers)
        event_consumer = await create_inventory_event_consumer(
            kafka_client,
            topic=settings.kafka_topic_orders,
            group_id="inventory-consumer",
            repo=repo,
        )
        consumer_task = asyncio.create_task(event_consumer.start_consuming())
        logger.info("Inventory event consumer started")
    except Exception as e:
        logger.warning("Kafka consumer no iniciado: %s", e)
    logger.info("Inventory service starting")
    yield
    if consumer_task:
        consumer_task.cancel()
        try:
            await consumer_task
        except asyncio.CancelledError:
            pass
    logger.info("Inventory service shutting down")


app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    lifespan=lifespan,
)
app.add_middleware(ObservabilityMiddleware, service_name=settings.app_name)
app.add_middleware(RequestIDMiddleware)
app.include_router(router)


@app.get("/health")
async def health():
    return {"status": "ok", "service": "inventory"}


@app.get("/ready")
async def ready():
    return {"status": "ready", "service": "inventory"}


@app.get("/metrics")
async def metrics():
    """Métricas Prometheus (latencia, tráfico, errores)."""
    from starlette.responses import Response
    return Response(
        content=generate_latest(REGISTRY),
        media_type=CONTENT_TYPE_LATEST,
    )
