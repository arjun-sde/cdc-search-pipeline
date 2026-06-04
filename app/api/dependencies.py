from functools import lru_cache

from app.core.config import Settings
from app.dao.impl.product_dao_impl import ProductDAOImpl
from app.search.factory import SearchQueryServiceFactory
from app.services.impl.product_search_service_impl import ProductSearchServiceImpl
from app.services.impl.product_service_impl import ProductServiceImpl


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings.from_env()


@lru_cache(maxsize=1)
def get_product_service() -> ProductServiceImpl:
    settings = get_settings()
    return ProductServiceImpl(ProductDAOImpl(settings.database_url))


@lru_cache(maxsize=1)
def get_product_search_service() -> ProductSearchServiceImpl:
    settings = get_settings()
    query_service = SearchQueryServiceFactory.create(settings)
    return ProductSearchServiceImpl(query_service)
