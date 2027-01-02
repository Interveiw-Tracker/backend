from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")

    database_url: str
    test_database_url: str = ""
    # Signs access tokens. There is no default, so the app does not start without one.
    jwt_secret: str = Field(min_length=32)


settings = Settings()  # type: ignore[call-arg]
