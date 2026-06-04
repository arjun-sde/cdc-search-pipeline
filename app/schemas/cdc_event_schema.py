from dataclasses import dataclass
from typing import Any, Dict, Optional


@dataclass(frozen=True)
class SearchDocumentChange:
    operation: str
    schema_name: str
    table_name: str
    document_id: str
    document: Optional[Dict[str, Any]]
    source_lsn: Optional[int]
    source_timestamp_ms: Optional[int]
