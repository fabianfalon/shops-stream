"""Middleware que enlaza request_id al contexto de logs y registra métricas HTTP."""
import time
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

import structlog

from .metrics import (
    HTTP_REQUEST_DURATION,
    HTTP_REQUESTS_TOTAL,
    HTTP_SERVER_ERRORS_TOTAL,
    normalize_path,
)


class ObservabilityMiddleware(BaseHTTPMiddleware):
    """
    Debe ir después de RequestIDMiddleware para tener request.state.request_id.
    - Enlaza request_id (y service si se configuró) al contexto de structlog.
    - Registra métricas Prometheus: latencia, contador por method/endpoint/status.
    """

    def __init__(self, app, service_name: str):
        super().__init__(app)
        self._service_name = service_name

    async def dispatch(self, request: Request, call_next) -> Response:
        request_id = getattr(request.state, "request_id", None)
        structlog.contextvars.bind_contextvars(
            request_id=request_id or "",
            service=self._service_name,
        )

        start = time.perf_counter()
        method = request.method
        path = request.url.path
        endpoint = normalize_path(path)

        response = None
        status = 500
        try:
            response = await call_next(request)
            status = response.status_code
            return response
        except Exception:
            raise
        finally:
            duration = time.perf_counter() - start
            status_str = str(status)
            HTTP_REQUESTS_TOTAL.labels(method=method, endpoint=endpoint, status=status_str).inc()
            HTTP_REQUEST_DURATION.labels(
                method=method, endpoint=endpoint, status=status_str
            ).observe(duration)
            if status >= 500:
                HTTP_SERVER_ERRORS_TOTAL.labels(method=method, endpoint=endpoint).inc()
            structlog.contextvars.unbind_contextvars("request_id", "service")
