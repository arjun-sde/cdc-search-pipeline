import json
import logging
from typing import Any, Callable, Dict

from app.consumers.interface.cdc_event_consumer_interface import CDCEventConsumerInterface

logger = logging.getLogger(__name__)


class KafkaCDCEventConsumer(CDCEventConsumerInterface):
    def __init__(self, bootstrap_servers: str, topic: str, consumer_group: str):
        self.bootstrap_servers = bootstrap_servers
        self.topic = topic
        self.consumer_group = consumer_group

    def consume(self, handler: Callable[[Dict[str, Any]], None]) -> None:
        try:
            from confluent_kafka import Consumer
        except ImportError as exc:
            raise RuntimeError(
                "Kafka mode requires confluent-kafka. Install requirements.txt before running in kafka mode."
            ) from exc

        consumer = Consumer(
            {
                "bootstrap.servers": self.bootstrap_servers,
                "group.id": self.consumer_group,
                "auto.offset.reset": "earliest",
                "enable.auto.commit": False,
            }
        )
        consumer.subscribe([self.topic])

        logger.info(
            "starting kafka CDC consumption",
            extra={"topic": self.topic, "bootstrap_servers": self.bootstrap_servers},
        )

        try:
            while True:
                message = consumer.poll(1.0)
                if message is None:
                    continue

                if message.error():
                    raise RuntimeError(f"kafka consumer error: {message.error()}")

                payload = json.loads(message.value().decode("utf-8"))
                handler(payload)
                consumer.commit(message=message, asynchronous=False)
        except KeyboardInterrupt:
            logger.info("stopping kafka CDC consumption")
        finally:
            consumer.close()
