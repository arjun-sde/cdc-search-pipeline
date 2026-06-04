import json
import logging
from typing import Any, Callable, Dict

from app.consumers.interface.cdc_event_consumer_interface import CDCEventConsumerInterface

logger = logging.getLogger(__name__)


class FileCDCEventConsumer(CDCEventConsumerInterface):
    def __init__(self, sample_events_path: str):
        self.sample_events_path = sample_events_path

    def consume(self, handler: Callable[[Dict[str, Any]], None]) -> None:
        logger.info("starting simulated CDC consumption", extra={"path": self.sample_events_path})

        with open(self.sample_events_path, "r", encoding="utf-8") as handle:
            for line_number, line in enumerate(handle, start=1):
                payload = line.strip()
                if not payload:
                    continue
                logger.info("processing simulated event", extra={"line_number": line_number})
                handler(json.loads(payload))
