from functools import lru_cache

from pydantic import field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "FarmOS API"
    app_env: str = "development"
    log_level: str = "INFO"
    secret_key: str = "dev-farmos-secret-key-min-32-characters-long"
    access_token_expire_minutes: int = 60
    algorithm: str = "HS256"

    database_url: str = "postgresql+asyncpg://farmos:farmos_dev@localhost:5411/farmos"
    sync_database_url: str = "postgresql+psycopg2://farmos:farmos_dev@localhost:5411/farmos"
    redis_url: str = "redis://localhost:6311/0"
    celery_broker_url: str = "redis://localhost:6311/1"
    celery_result_backend: str = "redis://localhost:6311/2"
    cors_origins: str = "http://localhost:5101,http://127.0.0.1:5101"
    rate_limit_per_minute: int = 120

    @field_validator("secret_key")
    @classmethod
    def validate_secret_key(cls, value: str) -> str:
        if len(value) < 32:
            raise ValueError("SECRET_KEY must be at least 32 characters")
        return value

    @model_validator(mode="after")
    def validate_prod_secret(self) -> "Settings":
        if self.app_env == "production" and "dev-farmos-secret-key" in self.secret_key:
            raise ValueError("Production SECRET_KEY must not use the default dev key")
        return self

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
