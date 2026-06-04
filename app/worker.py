import logging

from app.consumers.impl.file_cdc_event_consumer import FileCDCEventConsumer
from app.consumers.impl.kafka_cdc_event_consumer import KafkaCDCEventConsumer
from app.core.config import Settings
from app.core.log_config import configure_logging
from app.parsers.debezium_event_parser import DebeziumEventParser
from app.pipeline.cdc_pipeline import CDCPipeline
from app.search.factory import SearchSinkFactory
from app.search_indexers.impl.debezium_search_indexer_impl import DebeziumSearchIndexerImpl

logger = logging.getLogger(__name__)


def build_consumer(settings: Settings):
    if settings.cdc_source_mode == "simulate":
        return FileCDCEventConsumer(settings.sample_events_path)

    if settings.cdc_source_mode == "kafka":
        return KafkaCDCEventConsumer(
            bootstrap_servers=settings.kafka_bootstrap_servers,
            topic=settings.kafka_topic,
            consumer_group=settings.kafka_consumer_group,
        )

    raise ValueError(f"unsupported CDC source mode: {settings.cdc_source_mode}")


def main() -> None:
    settings = Settings.from_env()
    configure_logging(settings.log_level)

    logger.info(
        "starting CDC worker",
        extra={
            "source_mode": settings.cdc_source_mode,
            "search_provider": settings.search_provider,
        },
    )

    sink = SearchSinkFactory.create(settings)
    parser = DebeziumEventParser(settings.search_document_id_field)
    indexer = DebeziumSearchIndexerImpl(parser=parser, sink=sink)
    consumer = build_consumer(settings)
    pipeline = CDCPipeline(consumer=consumer, search_indexer=indexer)
    pipeline.run()


if __name__ == "__main__":
    main()
