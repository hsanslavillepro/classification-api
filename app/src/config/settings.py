from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field
from typing import Annotated, Any
from pydantic import field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict

LogLevel = Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]


class Settings(BaseSettings):
    app_name: str = Field(default="Classification API", alias="APP_NAME")
    app_version: str = Field(default="0.1.0", alias="APP_VERSION")
    app_description: str = Field(
        default="FastAPI classification project",
        alias="APP_DESCRIPTION",
    )
    environment: str = Field(default="local", alias="ENVIRONMENT")
    log_level: LogLevel = Field(default="DEBUG", alias="APP_LOG_LEVEL")
    
    classification_labels: Annotated[list[str], NoDecode]
    classification_model_name: str = Field(
        default="facebook/bart-large-mnli",
        alias="CLASSIFICATION_MODEL_NAME",
    )
    classification_model_cache_dir: Path = Field(
        default=Path(".cache/huggingface"),
        alias="CLASSIFICATION_MODEL_CACHE_DIR",
    )


    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


    @field_validator("classification_labels", mode="before")
    @classmethod
    def parse_classification_labels(cls, value: Any) -> list[str]:
        if isinstance(value, str):
            labels = [
                label.strip()
                for label in value.split(",")
                if label.strip()
            ]

            if not labels:
                raise ValueError(
                    "CLASSIFICATION_LABELS must contain at least one label"
                )

            return labels

        return value

@lru_cache
def get_settings() -> Settings:
    return Settings()
