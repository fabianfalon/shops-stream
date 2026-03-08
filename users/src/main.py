"""Punto de entrada del servicio users."""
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
from src.api.routes import auth_router, router
from src.config import settings
from src.infrastructure.repositories import InMemoryUserRepository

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

    from src.infrastructure.events import KafkaUserEventPublisher

    app.state.user_repository = InMemoryUserRepository()
    client = KafkaClient(bootstrap_servers=settings.kafka_bootstrap_servers)
    try:
        await client.start()
        app.state.kafka = client
    except Exception as e:
        logger.warning("Kafka no disponible: %s. Eventos no se publicarán.", e)
        app.state.kafka = None
    app.state.user_event_publisher = KafkaUserEventPublisher(getattr(app.state, "kafka", None))
    logger.info("Users service starting")
    yield
    if app.state.kafka:
        await app.state.kafka.stop()
    logger.info("Users service shutting down")


app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    lifespan=lifespan,
)
app.add_middleware(ObservabilityMiddleware, service_name=settings.app_name)
app.add_middleware(RequestIDMiddleware)
app.include_router(router)
app.include_router(auth_router)


@app.get("/health")
async def health():
    return {"status": "ok", "service": "users"}


@app.get("/ready")
async def ready():
    """Listo para recibir tráfico (Kafka opcional)."""
    return {"status": "ready", "service": "users"}


@app.get("/metrics")
async def metrics():
    """Métricas Prometheus (latencia, tráfico, errores)."""
    from starlette.responses import Response
    return Response(
        content=generate_latest(REGISTRY),
        media_type=CONTENT_TYPE_LATEST,
    )
