"""Métricas Prometheus (Four Golden Signals): latencia, tráfico, errores. Labels acotados."""
import re
from prometheus_client import Counter, Histogram, REGISTRY

# Patrón UUID simple para normalizar paths y acotar cardinalidad
_UUID_PATTERN = re.compile(
    r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$"
)


def normalize_path(path: str) -> str:
    """Reemplaza segmentos tipo UUID por {id} para acotar cardinalidad de métricas."""
    if not path or path == "/":
        return path
    parts = path.strip("/").split("/")
    normalized = [_UUID_PATTERN.sub("{id}", p) for p in parts]
    return "/" + "/".join(normalized)


# Latencia (Golden Signal 1)
HTTP_REQUEST_DURATION = Histogram(
    "http_request_duration_seconds",
    "Latencia de requests HTTP en segundos",
    ["method", "endpoint", "status"],
    buckets=(0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0),
)

# Tráfico (Golden Signal 2)
HTTP_REQUESTS_TOTAL = Counter(
    "http_requests_total",
    "Total de requests HTTP",
    ["method", "endpoint", "status"],
)

# Errores (Golden Signal 3) — contamos 4xx/5xx como status en el Counter anterior;
# este counter adicional permite alertar solo sobre 5xx si se desea
HTTP_SERVER_ERRORS_TOTAL = Counter(
    "http_server_errors_total",
    "Total de errores 5xx",
    ["method", "endpoint"],
)
