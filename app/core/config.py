import os
from dataclasses import dataclass


def _parse_bool(value: str, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    app_name: str
    log_level: str
    api_v1_str: str
    database_url: str
    cdc_source_mode: str
    sample_events_path: str
    kafka_bootstrap_servers: str
    kafka_topic: str
    kafka_consumer_group: str
    search_provider: str
    search_index_name: str
    search_document_id_field: str
    search_base_url: str
    search_username: str
    search_password: str
    search_verify_tls: bool
    mock_index_path: str

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            app_name=os.getenv("APP_NAME", "cdc-search-pipeline"),
            log_level=os.getenv("LOG_LEVEL", "INFO"),
            api_v1_str=os.getenv("API_V1_STR", "/api/v1"),
            database_url=os.getenv(
                "DATABASE_URL",
                "postgresql://postgres:postgres@localhost:5432/ecommerce",
            ),
            cdc_source_mode=os.getenv("CDC_SOURCE_MODE", "simulate").strip().lower(),
            sample_events_path=os.getenv(
                "SAMPLE_EVENTS_PATH",
                "samples/debezium/products-cdc.jsonl",
            ),
            kafka_bootstrap_servers=os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092"),
            kafka_topic=os.getenv("KAFKA_TOPIC", "ecommerce.public.products"),
            kafka_consumer_group=os.getenv("KAFKA_CONSUMER_GROUP", "cdc-search-indexer"),
            search_provider=os.getenv("SEARCH_PROVIDER", "mock").strip().lower(),
            search_index_name=os.getenv("SEARCH_INDEX_NAME", "products"),
            search_document_id_field=os.getenv("SEARCH_DOCUMENT_ID_FIELD", "id"),
            search_base_url=os.getenv("SEARCH_BASE_URL", "http://localhost:9200"),
            search_username=os.getenv("SEARCH_USERNAME", ""),
            search_password=os.getenv("SEARCH_PASSWORD", ""),
            search_verify_tls=_parse_bool(os.getenv("SEARCH_VERIFY_TLS"), default=False),
            mock_index_path=os.getenv("MOCK_INDEX_PATH", "var/mock-search-index/products.json"),
        )
