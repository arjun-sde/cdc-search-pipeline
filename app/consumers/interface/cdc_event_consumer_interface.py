from typing import Any, Callable, Dict


class CDCEventConsumerInterface:
    def consume(self, handler: Callable[[Dict[str, Any]], None]) -> None:
        raise NotImplementedError
