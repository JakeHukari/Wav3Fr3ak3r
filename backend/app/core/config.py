from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application configuration settings"""

    # API Settings
    API_V1_PREFIX: str = "/api/v1"
    PROJECT_NAME: str = "Wav3Fr3ak3r"
    VERSION: str = "1.0.0"
    DESCRIPTION: str = "Unified RF Security Testing Platform"

    # Server Settings
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    RELOAD: bool = True

    # CORS Settings
    CORS_ORIGINS: list = [
        "http://localhost:5173",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:3000",
    ]

    # Device Settings
    WIFI_PINEAPPLE_HOST: Optional[str] = None
    WIFI_PINEAPPLE_API_KEY: Optional[str] = None

    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "wav3fr3ak3r.log"

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
