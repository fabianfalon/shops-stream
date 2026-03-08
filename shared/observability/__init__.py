"""Observabilidad compartida: logging estructurado, métricas Prometheus, contexto de request."""
from .structlog_config import configure_observability, get_logger
from .metrics import REGISTRY, normalize_path  # noqa: F401
from .middleware import ObservabilityMiddleware

__all__ = [
    "configure_observability",
    "get_logger",
    "ObservabilityMiddleware",
    "REGISTRY",
    "normalize_path",
]
