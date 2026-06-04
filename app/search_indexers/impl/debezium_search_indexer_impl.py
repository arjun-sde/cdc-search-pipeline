import logging
from typing import Any, Dict

from app.parsers.debezium_event_parser import DebeziumEventParser
from app.search.interface.search_sink_interface import SearchSinkInterface
from app.search_indexers.interface.search_indexer_interface import SearchIndexerInterface

logger = logging.getLogger(__name__)


class DebeziumSearchIndexerImpl(SearchIndexerInterface):
    def __init__(self, parser: DebeziumEventParser, sink: SearchSinkInterface):
        self.parser = parser
        self.sink = sink

    def bootstrap(self) -> None:
        self.sink.ensure_index()

    def handle_message(self, message: Dict[str, Any]) -> None:
        change = self.parser.parse(message)

        logger.info(
            "applying CDC event to search sink",
            extra={
                "table": change.table_name,
                "operation": change.operation,
                "document_id": change.document_id,
            },
        )

        if change.operation == "d":
            self.sink.delete(change.document_id)
            return

        if change.document is None:
            raise ValueError("upsert operations require a document payload")

        self.sink.upsert(change.document_id, change.document)
