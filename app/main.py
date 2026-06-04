from fastapi import FastAPI

from app.api.v1.products import router as products_router
from app.core.config import Settings
from app.core.log_config import configure_logging

settings = Settings.from_env()
configure_logging(settings.log_level)

app = FastAPI(
    title=settings.app_name,
    description="FastAPI catalog service backed by PostgreSQL and a search projection.",
    version="0.1.0",
)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


app.include_router(products_router, prefix=settings.api_v1_str)
