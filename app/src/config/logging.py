import logging

from config.settings import Settings

LOGGER_NAME = "fastapi_template"
LOG_FORMAT = "%(asctime)s %(levelname)s [%(name)s] %(message)s"


def configure_logging(settings: Settings) -> logging.Logger:
    logging.basicConfig(
        level=settings.log_level,
        format=LOG_FORMAT,
        force=True,
    )

    logger = logging.getLogger(LOGGER_NAME)
    logger.setLevel(settings.log_level)
    return logger


def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(f"{LOGGER_NAME}.{name}")
