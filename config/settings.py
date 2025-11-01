"""
Configuration settings for the Contact Management System.

This module uses pydantic-settings to manage application configuration.
Settings can be overridden by environment variables. For example, to change the
log level, set the environment variable: `APP_LOG_LEVEL=DEBUG`.
"""

from pathlib import Path
from typing import Dict
from pydantic import computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application settings class.
    Defines default values and reads from environment variables.
    """

    # --- Database Settings ---
    DATA_DIR: Path = Path(__file__).resolve().parent.parent / "data"
    DATABASE_NAME: str = "contacts.db"

    @computed_field
    @property
    def DATABASE_PATH(self) -> Path:
        """
        Construct the full database path from the data directory and database name.
        """
        return self.DATA_DIR / self.DATABASE_NAME

    # --- Application Behavior ---
    PAGE_SIZE: int = 10

    # --- Validation Rules ---
    MAX_NAME_LENGTH: int = 50
    MAX_EMAIL_LENGTH: int = 100
    MAX_PHONE_LENGTH: int = 20
    MAX_ADDRESS_LENGTH: int = 200
    PHONE_PATTERN: str = r"^\+?[0-9\s\-()]{7,20}$"
    EMAIL_PATTERN: str = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"

    # --- Logging Configuration ---
    LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    LOG_LEVEL: str = "INFO"

    # --- Search Configuration ---
    FUZZY_SEARCH_WEIGHTS: Dict[str, int] = {
        "name": 10,
        "phone": 5,
        "email": 8,
        "address": 3,
    }
    FUZZY_SEARCH_THRESHOLD: int = 55

    # Pydantic-settings configuration
    model_config = SettingsConfigDict(
        env_prefix="APP_",
        case_sensitive=False,
        env_file=".env",
        env_file_encoding="utf-8",
    )


# Create a single, immutable instance of the settings to be used throughout the application
settings = Settings()
