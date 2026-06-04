from typing import Any, Dict

from app.schemas.cdc_event_schema import SearchDocumentChange


class DebeziumEventParser:
    def __init__(self, document_id_field: str = "id"):
        self.document_id_field = document_id_field

    def parse(self, raw_message: Dict[str, Any]) -> SearchDocumentChange:
        payload = raw_message.get("payload", raw_message)
        source = payload.get("source", {})
        operation = payload.get("op")
        before = payload.get("before")
        after = payload.get("after")

        if operation not in {"c", "u", "d", "r"}:
            raise ValueError(f"unsupported Debezium operation: {operation}")

        record = before if operation == "d" else after
        if record is None:
            raise ValueError("Debezium event did not contain a usable record image")

        if self.document_id_field not in record:
            raise ValueError(
                f"document id field '{self.document_id_field}' missing from Debezium record"
            )

        return SearchDocumentChange(
            operation=operation,
            schema_name=source.get("schema", "public"),
            table_name=source.get("table", "unknown"),
            document_id=str(record[self.document_id_field]),
            document=after if operation != "d" else None,
            source_lsn=source.get("lsn"),
            source_timestamp_ms=payload.get("ts_ms"),
        )
