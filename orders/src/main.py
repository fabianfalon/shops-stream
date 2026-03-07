"""Punto de entrada del servicio orders."""
import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest

from shared.middleware import RequestIDMiddleware
from shared.observability import (
    ObservabilityMiddleware,
    configure_observability,
    get_logger,
    REGISTRY,
)
from src.api.routes import router
from src.config import settings
from src.infrastructure.user_events_consumer import handle_user_event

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
    from shared.kafka import KafkaClient

    from src.infrastructure.events import KafkaOrderEventPublisher
    from src.infrastructure.repositories import InMemoryOrderRepository

    app.state.order_repository = InMemoryOrderRepository()
    client = KafkaClient(bootstrap_servers=settings.kafka_bootstrap_servers)
    try:
        await client.start()
        app.state.kafka = client
    except Exception as e:
        logger.warning("Kafka no disponible: %s. Eventos no se publicarán.", e)
        app.state.kafka = None
    app.state.order_event_publisher = KafkaOrderEventPublisher(getattr(app.state, "kafka", None))
    consumer_task = None
    if getattr(app.state, "kafka", None):
        try:
            consumer_task = asyncio.create_task(
                client.consume_events_async(
                    topics=[settings.kafka_topic_users],
                    group_id="orders-users-consumer",
                    handler=handle_user_event,
                )
            )
            logger.info("Orders consumiendo users.events")
        except Exception as e:
            logger.warning("Consumer users.events no iniciado: %s", e)
    logger.info("Orders service starting")
    yield
    if consumer_task:
        consumer_task.cancel()
        try:
            await consumer_task
        except asyncio.CancelledError:
            pass
    if getattr(app.state, "kafka", None):
        await app.state.kafka.stop()
    logger.info("Orders service shutting down")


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
    return {"status": "ok", "service": "orders"}


@app.get("/ready")
async def ready():
    return {"status": "ready", "service": "orders"}


@app.get("/metrics")
async def metrics():
    """Métricas Prometheus (latencia, tráfico, errores)."""
    from starlette.responses import Response
    return Response(
        content=generate_latest(REGISTRY),
        media_type=CONTENT_TYPE_LATEST,
    )
