"""Configuración de logging estructurado (structlog) para observabilidad."""
import logging
import sys
from typing import Any, Optional

import structlog


def configure_observability(
    service_name: str,
    log_level: str = "INFO",
    json_logs: bool = True,
) -> None:
    """
    Configura structlog para logs estructurados con contexto (request_id, service).
    Integra con logging estándar para que los logs salgan por stderr (visible en
    Docker, Sentry, GCP Cloud Logging, etc.).
    """
    level = getattr(logging, log_level.upper(), logging.INFO)

    # Logging estándar: un solo handler que imprime el mensaje tal cual (structlog ya lo formatea)
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stderr,
        level=level,
        force=True,
    )

    shared_processors: list[Any] = [
        structlog.stdlib.filter_by_level,
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
    ]
    if json_logs:
        shared_processors.append(structlog.processors.JSONRenderer())
    else:
        shared_processors.append(structlog.dev.ConsoleRenderer(colors=True))

    structlog.configure(
        processors=shared_processors,
        wrapper_class=structlog.stdlib.BoundLogger,
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )
    # Bind service name so all logs include it when set_context() is used
    structlog.contextvars.bind_contextvars(service=service_name)


def get_logger(name: Optional[str] = None) -> Any:
    """Devuelve un logger estructurado. Incluirá request_id y service si están en contexto."""
    return structlog.get_logger(name)
