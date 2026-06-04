from typing import Any, Dict


class SearchSinkInterface:
    def ensure_index(self) -> None:
        raise NotImplementedError

    def upsert(self, document_id: str, document: Dict[str, Any]) -> None:
        raise NotImplementedError

    def delete(self, document_id: str) -> None:
        raise NotImplementedError
