import os
import sys
from pathlib import Path

from loguru import logger
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).parent.parent


class Env(BaseSettings):
    env: str

    postgres_user: str
    postgres_password: str
    postgres_db: str
    postgres_host: str
    postgres_port: str

    postgres_test_db: str
    postgres_test_port: str

    rabbitmq_port: str
    rabbitmq_ui_port: str
    rabbitmq_host: str

    fastapi_host: str
    fastapi_port: str

    pythonpath: str

    model_config = SettingsConfigDict(env_file=None)


class LoggerConfig:
    format = "[{level}] ({time:YYYY-MM-DD hh:mm:ss A}): {message} at {module}.{function}, line {line}"

    @staticmethod
    def setup(level: str = "INFO") -> None:
        logger.remove()
        logger.add(sys.stderr, format=LoggerConfig.format, level=level)


def load_env() -> Env:
    if os.getenv("ENV") == "docker":
        env_file = BASE_DIR / ".env"
    else:
        env_file = BASE_DIR / ".env.local"
    return Env(_env_file=str(env_file))
