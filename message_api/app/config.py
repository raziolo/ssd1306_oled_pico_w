from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    database_url: str = Field(alias="DATABASE_URL")
    token_digest: str = Field(alias="TOKEN_DIGEST")
    message_row_id: int = Field(default=1, alias="MESSAGE_ROW_ID")
    api_prefix: str = Field(default="/api/v1", alias="API_PREFIX")


@lru_cache
def get_settings() -> Settings:
    return Settings()
