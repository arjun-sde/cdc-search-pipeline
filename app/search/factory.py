from app.core.config import Settings
from app.search.impl.elasticsearch_sink import ElasticsearchSink
from app.search.impl.mock_search_sink import MockSearchSink
from app.search.impl.opensearch_sink import OpenSearchSink
from app.search.interface.search_sink_interface import SearchSinkInterface
from app.search_queries.impl.elasticsearch_product_search_query_service import (
    ElasticsearchProductSearchQueryService,
)
from app.search_queries.impl.mock_product_search_query_service import MockProductSearchQueryService
from app.search_queries.impl.opensearch_product_search_query_service import (
    OpenSearchProductSearchQueryService,
)
from app.search_queries.interface.product_search_query_service_interface import (
    ProductSearchQueryServiceInterface,
)


class SearchSinkFactory:
    @staticmethod
    def create(settings: Settings) -> SearchSinkInterface:
        if settings.search_provider == "mock":
            return MockSearchSink(settings.mock_index_path)

        if settings.search_provider == "elasticsearch":
            return ElasticsearchSink(
                index_name=settings.search_index_name,
                base_url=settings.search_base_url,
                username=settings.search_username,
                password=settings.search_password,
                verify_tls=settings.search_verify_tls,
            )

        if settings.search_provider == "opensearch":
            return OpenSearchSink(
                index_name=settings.search_index_name,
                base_url=settings.search_base_url,
                username=settings.search_username,
                password=settings.search_password,
                verify_tls=settings.search_verify_tls,
            )

        raise ValueError(f"unsupported search provider: {settings.search_provider}")


class SearchQueryServiceFactory:
    @staticmethod
    def create(settings: Settings) -> ProductSearchQueryServiceInterface:
        if settings.search_provider == "mock":
            return MockProductSearchQueryService(settings.mock_index_path)

        if settings.search_provider == "elasticsearch":
            return ElasticsearchProductSearchQueryService(
                index_name=settings.search_index_name,
                base_url=settings.search_base_url,
                username=settings.search_username,
                password=settings.search_password,
                verify_tls=settings.search_verify_tls,
            )

        if settings.search_provider == "opensearch":
            return OpenSearchProductSearchQueryService(
                index_name=settings.search_index_name,
                base_url=settings.search_base_url,
                username=settings.search_username,
                password=settings.search_password,
                verify_tls=settings.search_verify_tls,
            )

        raise ValueError(f"unsupported search provider: {settings.search_provider}")
