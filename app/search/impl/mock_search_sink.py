import json
import os
from typing import Any, Dict

from app.search.interface.search_sink_interface import SearchSinkInterface


class MockSearchSink(SearchSinkInterface):
    def __init__(self, index_file_path: str):
        self.index_file_path = index_file_path

    def ensure_index(self) -> None:
        os.makedirs(os.path.dirname(self.index_file_path), exist_ok=True)
        if not os.path.exists(self.index_file_path):
            self._write_documents({})

    def upsert(self, document_id: str, document: Dict[str, Any]) -> None:
        documents = self._read_documents()
        documents[document_id] = document
        self._write_documents(documents)

    def delete(self, document_id: str) -> None:
        documents = self._read_documents()
        documents.pop(document_id, None)
        self._write_documents(documents)

    def _read_documents(self) -> Dict[str, Any]:
        if not os.path.exists(self.index_file_path):
            return {}

        with open(self.index_file_path, "r", encoding="utf-8") as handle:
            content = handle.read().strip()
            return json.loads(content) if content else {}

    def _write_documents(self, documents: Dict[str, Any]) -> None:
        with open(self.index_file_path, "w", encoding="utf-8") as handle:
            json.dump(documents, handle, indent=2, sort_keys=True)
