"""
Cliente Kafka simple para publicar y consumir eventos.
Uso: inyectar get_kafka_client en los handlers que necesiten Kafka.
"""
import asyncio
import json
import logging
from typing import Awaitable, Callable, Optional

from aiokafka import AIOKafkaConsumer, AIOKafkaProducer
from aiokafka.errors import GroupCoordinatorNotAvailableError, KafkaError

logger = logging.getLogger(__name__)

# Reintentos al conectar (group coordinator puede no estar listo al inicio)
DEFAULT_CONNECT_RETRIES = 12
DEFAULT_RETRY_DELAY_SEC = 5


class KafkaClient:
    """Cliente para producir y consumir mensajes en Kafka."""

    def __init__(self, bootstrap_servers: str):
        self.bootstrap_servers = bootstrap_servers
        self._producer: Optional[AIOKafkaProducer] = None

    async def start(self) -> None:
        """Inicia el producer."""
        self._producer = AIOKafkaProducer(
            bootstrap_servers=self.bootstrap_servers,
            value_serializer=lambda v: json.dumps(v, default=str).encode("utf-8"),
        )
        await self._producer.start()
        logger.info("Kafka producer started")

    async def stop(self) -> None:
        """Detiene el producer."""
        if self._producer:
            await self._producer.stop()
            self._producer = None
            logger.info("Kafka producer stopped")

    async def publish(self, topic: str, value: dict, key: Optional[str] = None) -> None:
        """Publica un evento en un topic."""
        if not self._producer:
            raise RuntimeError("Kafka producer not started")
        key_bytes = key.encode("utf-8") if key else None
        await self._producer.send_and_wait(topic, value=value, key=key_bytes)
        logger.debug("Published to %s: %s", topic, value.get("event_type", ""))

    async def consume_events_async(
        self,
        topics: list[str],
        group_id: str,
        handler: Callable[[dict], Awaitable[None]],
        *,
        max_connect_retries: int = DEFAULT_CONNECT_RETRIES,
        retry_delay_sec: int = DEFAULT_RETRY_DELAY_SEC,
    ) -> None:
        """
        Consume eventos de los topics y ejecuta handler por cada mensaje.
        Reintenta la conexión si Kafka (group coordinator) no está listo.
        Cierra el consumer correctamente en cancelación o salida.
        """
        consumer: Optional[AIOKafkaConsumer] = None

        for attempt in range(max_connect_retries):
            consumer = AIOKafkaConsumer(
                *topics,
                bootstrap_servers=self.bootstrap_servers,
                group_id=group_id,
                value_deserializer=lambda m: json.loads(m.decode("utf-8")),
            )
            try:
                await consumer.start()
                logger.info("Kafka consumer connected (topics=%s)", topics)
                break
            except (GroupCoordinatorNotAvailableError, OSError, ConnectionError, KafkaError) as e:
                try:
                    await consumer.stop()
                except Exception:
                    pass
                consumer = None
                if attempt == max_connect_retries - 1:
                    logger.error("Kafka no disponible tras %d intentos: %s", max_connect_retries, e)
                    return
                logger.warning(
                    "Kafka no listo (intento %d/%d), reintento en %ds: %s",
                    attempt + 1,
                    max_connect_retries,
                    retry_delay_sec,
                    e,
                )
                await asyncio.sleep(retry_delay_sec)
            except asyncio.CancelledError:
                try:
                    await consumer.stop()
                except Exception:
                    pass
                raise
            except Exception:
                try:
                    await consumer.stop()
                except Exception:
                    pass
                raise

        if consumer is None:
            return

        try:
            async for msg in consumer:
                await handler(msg.value)
        except asyncio.CancelledError:
            logger.info("Kafka consumer cancelled, closing")
            try:
                await asyncio.shield(consumer.stop())
            except Exception:
                pass
            raise
        finally:
            if consumer is not None:
                try:
                    await consumer.stop()
                except Exception:
                    pass
