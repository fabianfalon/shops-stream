"""
Handlers de eventos para el dominio de inventario.
Cada evento tiene un handler dedicado; el dispatcher los invoca por event_type.
"""
import logging
from typing import Any
from uuid import UUID

from src.application.use_cases import ReserveStockUseCase, ReleaseStockUseCase
from src.domain.repositories import ProductRepository

logger = logging.getLogger(__name__)


async def setup_event_handlers(
    repo: ProductRepository,
) -> dict[str, Any]:
    """
    Configura y devuelve el mapa event_type -> handler (coroutine).
    Los handlers reciben (event_data: dict) y son async.
    """
    reserve_use_case = ReserveStockUseCase(repo)
    release_use_case = ReleaseStockUseCase(repo)

    async def handle_order_created(event_data: dict[str, Any]) -> None:
        order_id = event_data.get("order_id")
        logger.info("[INVENTORY] Consumiendo evento order.created → orden %s", order_id)
        for item in event_data.get("items", []):
            product_id_raw = item.get("product_id")
            quantity_raw = item.get("quantity")
            if product_id_raw is None or quantity_raw is None:
                logger.warning("[INVENTORY] Item inválido (falta product_id o quantity): %s", item)
                continue
            try:
                product_id = UUID(product_id_raw)
                quantity = int(quantity_raw)
            except (ValueError, TypeError):
                logger.warning("[INVENTORY] Item con product_id o quantity inválidos: %s", item)
                continue
            result = await reserve_use_case.execute(
                product_id=product_id,
                quantity=quantity,
                order_id=UUID(order_id),
            )
            if result is None:
                logger.warning(
                    "[INVENTORY] Producto %s no existe en inventario; crear el producto antes de crear la orden",
                    product_id,
                )
            else:
                logger.info(
                    "[INVENTORY] Stock reservado: product_id=%s, quantity=%s (orden %s)",
                    product_id,
                    quantity,
                    order_id,
                )
        logger.info("[INVENTORY] order.created procesado para orden %s", order_id)

    async def handle_order_cancelled(event_data: dict[str, Any]) -> None:
        order_id = event_data.get("order_id")
        logger.info("[INVENTORY] Consumiendo evento order.status_changed (cancelled) → orden %s", order_id)
        for item in event_data.get("items") or []:
            product_id_raw = item.get("product_id")
            quantity_raw = item.get("quantity")
            if product_id_raw is None or quantity_raw is None:
                logger.warning("[INVENTORY] Item inválido (falta product_id o quantity): %s", item)
                continue
            try:
                product_id = UUID(product_id_raw)
                quantity = int(quantity_raw)
            except (ValueError, TypeError):
                logger.warning("[INVENTORY] Item con product_id o quantity inválidos: %s", item)
                continue
            result = await release_use_case.execute(product_id=product_id, quantity=quantity)
            if result is None:
                logger.warning("[INVENTORY] Producto %s no encontrado al liberar stock", product_id)
            else:
                logger.info("[INVENTORY] Stock liberado: product_id=%s, quantity=%s", product_id, quantity)
        logger.info("[INVENTORY] order cancelled procesado para orden %s", order_id)

    return {
        "order.created": handle_order_created,
        # order.status_changed con new_status=cancelled se despacha con clave compuesta
        "order.status_changed:cancelled": handle_order_cancelled,
    }
