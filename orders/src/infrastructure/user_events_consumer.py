"""
Consumidor de eventos de usuarios (users.events).
Orders escucha para saber cuándo se crean/actualizan usuarios (útil para validar o sincronizar).
Logs estructurados para Loki (event_type, user_id, event_id).
"""
from typing import Any

from shared.observability import get_logger

logger = get_logger(__name__)


async def handle_user_event(event_data: dict[str, Any]) -> None:
    """Handler de eventos user.created y user.updated. Log estructurado para Loki."""
    event_type = event_data.get("event_type")
    user_id = event_data.get("user_id")
    event_id = event_data.get("event_id")
    logger.info(
        "event_consumed",
        event_type=event_type,
        user_id=user_id,
        event_id=event_id,
        email=event_data.get("email"),
    )
