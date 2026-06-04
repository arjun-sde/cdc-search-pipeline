from typing import Any, Dict


class SearchIndexerInterface:
    def bootstrap(self) -> None:
        raise NotImplementedError

    def handle_message(self, message: Dict[str, Any]) -> None:
        raise NotImplementedError
