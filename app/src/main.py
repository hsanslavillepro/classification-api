from contextlib import asynccontextmanager
from collections.abc import AsyncIterator
from typing import Protocol

from anyio import to_thread
from fastapi import FastAPI

from config import configure_logging, get_settings
from controllers.classification_controller import classification_service
from generated.apis.classification_api import router as classification_api_router
from generated.apis.probes_api import router as probes_api_router


settings = get_settings()
logger = configure_logging(settings)
logger.debug("Starting application with environment=%s", settings.environment)


class StartupClassificationService(Protocol):
    def load(self) -> None: ...


def create_app(
    startup_classification_service: StartupClassificationService = classification_service,
) -> FastAPI:
    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        logger.info(
            "Loading classification model=%s cache_dir=%s",
            settings.classification_model_name,
            settings.classification_model_cache_dir,
        )
        await to_thread.run_sync(startup_classification_service.load)
        logger.info("Classification model loaded")
        yield

    fastapi_app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description=settings.app_description,
        lifespan=lifespan,
    )

    fastapi_app.include_router(classification_api_router)
    fastapi_app.include_router(probes_api_router)

    return fastapi_app


app = create_app()
