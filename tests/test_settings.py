import pytest
from pathlib import Path
from config.settings import settings, Settings


class TestSettings:

    def test_default_settings_are_loaded(self):
        """
        Test that the default values are correctly loaded into the global settings instance.
        """
        assert settings.DATABASE_NAME == "contacts.db"
        assert settings.PAGE_SIZE == 10
        assert settings.LOG_LEVEL == "INFO"
        assert settings.MAX_NAME_LENGTH == 50
        assert isinstance(settings.DATABASE_PATH, Path)
        assert settings.DATABASE_PATH.name == "contacts.db"

    def test_environment_variable_override(self, monkeypatch):
        """
        Test that settings can be overridden by environment variables.
        Pydantic reads environment variables on instantiation, so we create a new Settings object.
        """
        # Set environment variables to override defaults
        monkeypatch.setenv("APP_LOG_LEVEL", "DEBUG")
        monkeypatch.setenv("APP_PAGE_SIZE", "99")
        monkeypatch.setenv("APP_DATABASE_NAME", "test_override.db")

        # Create a new Settings instance to load the environment variables
        overridden_settings = Settings()

        assert overridden_settings.LOG_LEVEL == "DEBUG"
        assert (
            overridden_settings.PAGE_SIZE == 99
        )  # Tests type coercion from str to int
        assert overridden_settings.DATABASE_NAME == "test_override.db"

        # Verify that the DATABASE_PATH is updated accordingly
        assert overridden_settings.DATABASE_PATH.name == "test_override.db"

    def test_case_insensitivity_of_env_vars(self, monkeypatch):
        """
        Test that environment variable names are case-insensitive.
        """
        monkeypatch.setenv("app_log_level", "WARNING")  # Use lowercase

        # Create a new Settings instance
        overridden_settings = Settings()

        assert overridden_settings.LOG_LEVEL == "WARNING"
