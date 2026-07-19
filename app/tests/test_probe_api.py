from unittest.mock import Mock

import pytest

from config import LOGGER_NAME
from config.settings import Settings
from controllers.classification_controller import ClassificationController
from controllers.probe_controller import ProbeController
from generated.apis.classification_api_base import BaseClassificationApi
from generated.apis.probes_api_base import BaseProbesApi
from main import app, create_app


controller = ProbeController()
classification_controller = ClassificationController()


def test_api_routes_are_registered() -> None:
    paths = set(app.openapi()["paths"])

    assert "/health" in paths
    assert "/ready" in paths
    assert "/live" in paths
    assert "/startup" in paths


@pytest.mark.anyio
async def test_application_startup_loads_classification_service_with_mock() -> None:
    mocked_classification_service = Mock()
    test_app = create_app(
        startup_classification_service=mocked_classification_service
    )

    async with test_app.router.lifespan_context(test_app):
        pass

    mocked_classification_service.load.assert_called_once_with()

@pytest.mark.anyio
async def test_probe_controllers() -> None:
    assert (await controller.get_health()).model_dump() == {"status": "ok"}
    assert (await controller.get_ready()).model_dump() == {"status": "ready"}
    assert (await controller.get_live()).model_dump() == {"status": "alive"}
    assert (await controller.get_startup()).model_dump() == {"status": "started"}


def test_controller_implements_generated_contract_operations() -> None:
    generated_operation_names = {
        name
        for base in (BaseProbesApi,)
        for name in base.__dict__
        if name.startswith("get_")
    }

    for operation_name in generated_operation_names:
        assert hasattr(controller, operation_name)


def test_classification_controller_implements_generated_contract_operations() -> None:
    generated_operation_names = {
        name
        for name in BaseClassificationApi.__dict__
        if name.startswith("classify_")
    }

    for operation_name in generated_operation_names:
        assert hasattr(classification_controller, operation_name)


def test_settings_can_be_loaded_from_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("APP_NAME", "Configured API")
    monkeypatch.setenv("APP_LOG_LEVEL", "INFO")

    settings = Settings()

    assert settings.app_name == "Configured API"
    assert settings.environment == "local"
    assert settings.log_level == "INFO"


def test_application_logger_is_named_once() -> None:
    assert LOGGER_NAME == "fastapi_template"
