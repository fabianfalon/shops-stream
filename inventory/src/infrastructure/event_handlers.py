"""
Handlers de eventos para el dominio de inventario.
Cada evento tiene un handler dedicado; el dispatcher los invoca por event_type.
Logs estructurados para Loki (event_type, order_id, product_id).
"""
from typing import Any
from uuid import UUID

from shared.observability import get_logger

from src.application.use_cases import ReserveStockUseCase, ReleaseStockUseCase
from src.domain.repositories import ProductRepository

logger = get_logger(__name__)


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
        logger.info(
            "event_handler_order_created",
            event_type="order.created",
            order_id=order_id,
            event_id=event_data.get("event_id"),
        )
        for item in event_data.get("items", []):
            product_id_raw = item.get("product_id")
            quantity_raw = item.get("quantity")
            if product_id_raw is None or quantity_raw is None:
                logger.warning("invalid_item_missing_fields", order_id=order_id, item=item)
                continue
            try:
                product_id = UUID(product_id_raw)
                quantity = int(quantity_raw)
            except (ValueError, TypeError):
                logger.warning("invalid_item_bad_types", order_id=order_id, item=item)
                continue
            result = await reserve_use_case.execute(
                product_id=product_id,
                quantity=quantity,
                order_id=UUID(order_id),
            )
            if result is None:
                logger.warning(
                    "product_not_in_inventory",
                    product_id=str(product_id),
                    order_id=order_id,
                )
            else:
                logger.info(
                    "stock_reserved",
                    event_type="order.created",
                    product_id=str(product_id),
                    quantity=quantity,
                    order_id=order_id,
                )
        logger.info("event_handler_order_created_done", event_type="order.created", order_id=order_id)

    async def handle_order_cancelled(event_data: dict[str, Any]) -> None:
        order_id = event_data.get("order_id")
        logger.info(
            "event_handler_order_cancelled",
            event_type="order.status_changed",
            new_status="cancelled",
            order_id=order_id,
            event_id=event_data.get("event_id"),
        )
        for item in event_data.get("items") or []:
            product_id_raw = item.get("product_id")
            quantity_raw = item.get("quantity")
            if product_id_raw is None or quantity_raw is None:
                logger.warning("invalid_item_missing_fields", order_id=order_id, item=item)
                continue
            try:
                product_id = UUID(product_id_raw)
                quantity = int(quantity_raw)
            except (ValueError, TypeError):
                logger.warning("invalid_item_bad_types", order_id=order_id, item=item)
                continue
            result = await release_use_case.execute(product_id=product_id, quantity=quantity)
            if result is None:
                logger.warning("product_not_found_release", product_id=str(product_id), order_id=order_id)
            else:
                logger.info(
                    "stock_released",
                    event_type="order.status_changed",
                    new_status="cancelled",
                    product_id=str(product_id),
                    quantity=quantity,
                    order_id=order_id,
                )
        logger.info(
            "event_handler_order_cancelled_done",
            event_type="order.status_changed",
            new_status="cancelled",
            order_id=order_id,
        )

    return {
        "order.created": handle_order_created,
        # order.status_changed con new_status=cancelled se despacha con clave compuesta
        "order.status_changed:cancelled": handle_order_cancelled,
    }
