from fastapi import FastAPI

from config import configure_logging, get_settings
from generated.apis.default_api import router as default_api_router
from generated.apis.probes_api import router as probes_api_router


settings = get_settings()
logger = configure_logging(settings)
logger.debug("Starting application with environment=%s", settings.environment)

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=settings.app_description,
)

app.include_router(default_api_router)
app.include_router(probes_api_router)
