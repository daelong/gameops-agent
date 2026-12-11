from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="GAMEOPS_", str_strip_whitespace=True)

    app_name: str = Field(default="GameOps AI", min_length=1)
    database_url: SecretStr | None = Field(
        default=None, validation_alias="DATABASE_URL"
    )

    @field_validator("database_url", mode="before")
    @classmethod
    def empty_database_url_is_unset(cls, value: object) -> object:
        if isinstance(value, str) and not value.strip():
            return None
        return value
