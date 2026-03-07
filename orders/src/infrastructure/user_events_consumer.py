"""
Consumidor de eventos de usuarios (users.events).
Orders escucha para saber cuándo se crean/actualizan usuarios (útil para validar o sincronizar).
Por ahora solo registra en log para hacer visible el flujo de eventos.
"""
import logging
from typing import Any

logger = logging.getLogger(__name__)


async def handle_user_event(event_data: dict[str, Any]) -> None:
    """Handler de eventos user.created y user.updated. Solo log para demostrar consumo."""
    event_type = event_data.get("event_type")
    user_id = event_data.get("user_id")
    if event_type == "user.created":
        logger.info(
            "[ORDERS] Consumiendo user.created → user_id=%s, email=%s",
            user_id,
            event_data.get("email"),
        )
    elif event_type == "user.updated":
        logger.info(
            "[ORDERS] Consumiendo user.updated → user_id=%s",
            user_id,
        )
