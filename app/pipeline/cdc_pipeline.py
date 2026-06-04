from app.consumers.interface.cdc_event_consumer_interface import CDCEventConsumerInterface
from app.search_indexers.interface.search_indexer_interface import SearchIndexerInterface


class CDCPipeline:
    def __init__(
        self,
        consumer: CDCEventConsumerInterface,
        search_indexer: SearchIndexerInterface,
    ):
        self.consumer = consumer
        self.search_indexer = search_indexer

    def run(self) -> None:
        self.search_indexer.bootstrap()
        self.consumer.consume(self.search_indexer.handle_message)
