from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="GAMEOPS_", str_strip_whitespace=True)

    app_name: str = Field(default="GameOps AI", min_length=1)
