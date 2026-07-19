# Fast API Template

This project is a starter project for FastAPI projects. It helps start a standard FastAPI API from an OpenAPI contract.

## API contract

The starter OpenAPI specification is available in `openapi.yaml`.

It defines:

- `GET /hello`
- `GET /health`
- `GET /ready`
- `GET /live`
- `GET /startup`

The probe endpoints are suitable for Kubernetes health, readiness, liveness, and startup checks.

## Run locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
fastapi dev app/src/main.py
```

The API will be available at `http://localhost:8000`.

## Run tests

```bash
pytest
```

## Configuration

Configuration lives in:

```text
app/src/config/settings.py
```

It uses `pydantic-settings` to load values from environment variables and an
optional `.env` file.

Example:

```bash
APP_NAME="My API"
APP_VERSION="1.2.3"
ENVIRONMENT="dev"
APP_LOG_LEVEL=DEBUG
CLASSIFICATION_LABELS="Shopping,Cinema,Bank"
CLASSIFICATION_MODEL_CACHE_DIR=".cache/huggingface"
```

Use configuration in application code through:

```python
from config import get_settings

settings = get_settings()
```

The FastAPI app reads its title, version, and description from this
configuration.

`CLASSIFICATION_LABELS` is a comma-separated list of categories passed to the
zero-shot `facebook/bart-large-mnli` classifier.
`CLASSIFICATION_MODEL_CACHE_DIR` controls where the Hugging Face model and
tokenizer files are downloaded.

Logging is configured in:

```text
app/src/config/logging.py
```

`main.py` creates one application logger named `fastapi_template`. Application
modules should create child loggers through:

```python
from config import get_logger

logger = get_logger(__name__)
```

The log level is controlled with `APP_LOG_LEVEL`, which is convenient for Docker
or Kubernetes environment configuration:

```yaml
environment:
  APP_LOG_LEVEL: DEBUG
```

## Regenerate contract

When `openapi.yaml` changes, regenerate the FastAPI contract code:

```bash
python scripts/generate_contract.py
```

This uses the official OpenAPI Generator `python-fastapi` server generator. It generates:

- `app/src/generated/generated/apis/<tag>_api.py`
- `app/src/generated/apis/<tag>_api.py`
- `app/src/generated/apis/<tag>_api_base.py`
- `app/src/generated/models/*.py`

The handwritten controller implements the generated `Base*Api` classes.

## Generated implementation bridge

The official `python-fastapi` generator discovers endpoint implementations by
importing modules inside its generated implementation package:

```text
app/src/generated/impl/
```

The generator script creates this bridge file:

```text
app/src/generated/impl/default_controller.py
```

It only imports the handwritten controller:

```python
from controllers.default_controller import DefaultController
```

This import registers `DefaultController` as a subclass of the generated
`BaseDefaultApi` and `BaseProbesApi` classes. The generated routers then call
that implementation.

This keeps generated code separate from handwritten code:

- generated contract code stays under `app/src/generated`
- handwritten implementation stays under `app/src/controllers`
- generated files can be recreated from `openapi.yaml` without overwriting the
  controller implementation
