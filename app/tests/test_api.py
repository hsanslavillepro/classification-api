import pytest

from config import LOGGER_NAME
from config.settings import Settings
from controllers.default_controller import DefaultController
from generated.apis.default_api_base import BaseDefaultApi
from generated.apis.probes_api_base import BaseProbesApi
from main import app


controller = DefaultController()


def test_api_routes_are_registered() -> None:
    paths = set(app.openapi()["paths"])

    assert "/hello" in paths
    assert "/health" in paths
    assert "/ready" in paths
    assert "/live" in paths
    assert "/startup" in paths


@pytest.mark.anyio
async def test_hello_controller() -> None:
    response = await controller.get_hello()

    assert response.model_dump() == {"message": "Hello from FastAPI template"}


@pytest.mark.anyio
async def test_probe_controllers() -> None:
    assert (await controller.get_health()).model_dump() == {"status": "ok"}
    assert (await controller.get_ready()).model_dump() == {"status": "ready"}
    assert (await controller.get_live()).model_dump() == {"status": "alive"}
    assert (await controller.get_startup()).model_dump() == {"status": "started"}


def test_controller_implements_generated_contract_operations() -> None:
    generated_operation_names = {
        name
        for base in (BaseDefaultApi, BaseProbesApi)
        for name in base.__dict__
        if name.startswith("get_")
    }

    for operation_name in generated_operation_names:
        assert hasattr(controller, operation_name)


def test_settings_can_be_loaded_from_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("APP_NAME", "Configured API")
    monkeypatch.setenv("APP_LOG_LEVEL", "INFO")

    settings = Settings()

    assert settings.app_name == "Configured API"
    assert settings.environment == "local"
    assert settings.log_level == "INFO"


def test_application_logger_is_named_once() -> None:
    assert LOGGER_NAME == "fastapi_template"
