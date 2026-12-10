import os
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    host: str = "0.0.0.0"
    port: int = 8000
    yolo_model_path: str = "models/yolo26n.pt"
    yolo_custom_classes: str = ""
    yolo_imgsz: int = 960
    confidence_threshold: float = 0.5
    device: str = "auto"
    backend_url: str = "http://localhost:5000"
    log_level: str = "INFO"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings instance."""
    return Settings()
