from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Pathology Lab Report Generator"
    cors_origins: list[str] = ["http://127.0.0.1:5500", "http://localhost:5500"]
    model_config = SettingsConfigDict(env_prefix="LAB_", env_file=".env", extra="ignore")


settings = Settings()
