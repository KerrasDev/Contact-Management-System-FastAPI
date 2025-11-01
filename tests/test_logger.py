# tests/test_logger.py
import logging
import os
import sys
from pathlib import Path

import pytest

from config.settings import settings
from utils.logger import get_database_logger, get_logger, get_ui_logger, setup_logger


class TestLogger:

    def test_setup_logger_basic_configuration(self, caplog):
        """Test basic logger setup with default settings."""
        logger_name = "test_basic"
        logger = setup_logger(logger_name, force_reconfigure=True)

        assert logger.name == logger_name
        assert logger.level == getattr(logging, settings.LOG_LEVEL.upper())
        assert len(logger.handlers) >= 1  # At least console handler

        # Test logging a message
        with caplog.at_level(logging.INFO, logger=logger_name):
            logger.propagate = True  # Allow caplog to capture
            test_message = "This is a basic test."
            logger.info(test_message)
            logger.propagate = False

        # Check if message was captured
        assert any(test_message in record.message for record in caplog.records)

    def test_setup_logger_is_idempotent(self):
        """Test that calling setup_logger multiple times doesn't add handlers."""
        logger_name = "test_idempotent"

        # First call
        logger1 = setup_logger(logger_name, force_reconfigure=True)
        handler_count_1 = len(logger1.handlers)

        # Second call without force_reconfigure
        logger2 = setup_logger(logger_name)
        handler_count_2 = len(logger2.handlers)

        # Should be same logger instance and same handler count
        assert logger1 is logger2
        assert handler_count_1 == handler_count_2

    def test_file_logging(self, tmp_path: Path):
        """Test that the logger correctly writes to a file."""
        log_file = tmp_path / "test.log"
        logger_name = "test_file"

        logger = setup_logger(
            name=logger_name, log_file=str(log_file), force_reconfigure=True
        )

        # Should have at least 1 handler (console), file handler is optional
        assert len(logger.handlers) >= 1

        test_message = "This message should be in the file."
        logger.warning(test_message)

        # Verify file was created and contains message
        assert log_file.exists()
        log_content = log_file.read_text()
        assert test_message in log_content

    def test_custom_format_string(self, capsys):
        """Test that a custom format string is applied correctly."""
        logger_name = "test_format"
        custom_format = "TEST-FORMAT - %(levelname)s - %(message)s"

        logger = setup_logger(
            name=logger_name, format_string=custom_format, force_reconfigure=True
        )

        # Log a message - this should use the custom format
        logger.info("Custom format check")

        # Get the output and check format
        captured = capsys.readouterr()
        assert "TEST-FORMAT - INFO - Custom format check" in captured.out

    def test_get_logger_convenience_function(self):
        """Test the get_logger() convenience function."""
        # Test default logger
        default_logger = get_logger()
        assert default_logger.name == "app"  # Should use the default name 'app'

        # Test named logger
        named_logger = get_logger("my_module")
        assert named_logger.name == "my_module"
        assert default_logger is not named_logger

    def test_specialized_loggers(self):
        """Test the pre-configured specialized loggers."""
        # Get specialized loggers
        db_logger = get_database_logger()
        ui_logger = get_ui_logger()

        # Check logger names (should match implementation)
        assert db_logger.name == "app.database"
        assert ui_logger.name == "app.ui"

        # Test they are different instances
        assert db_logger is not ui_logger

        # Test they can log without errors
        try:
            db_logger.info("Database operation completed")
            ui_logger.warning("User interface warning")
            # If no exception, test passes
            assert True
        except Exception:
            assert False, "Specialized loggers should log without errors"

    def test_force_reconfigure(self, tmp_path: Path):
        """Test that force_reconfigure removes old handlers."""
        logger_name = "test_reconfig"
        log_file_1 = tmp_path / "first.log"
        log_file_2 = tmp_path / "second.log"

        # Initial configuration
        logger = setup_logger(
            logger_name, log_file=str(log_file_1), force_reconfigure=True
        )
        initial_handler_count = len(logger.handlers)

        # Reconfigure with different file
        logger = setup_logger(
            logger_name, log_file=str(log_file_2), force_reconfigure=True
        )
        final_handler_count = len(logger.handlers)

        # Should have same number of handlers (replaced, not added)
        assert initial_handler_count == final_handler_count

        # Test that logging works after reconfiguration
        test_message = "After reconfiguration"
        logger.info(test_message)

        # Check new file contains the messageG
        assert log_file_2.exists()
        assert test_message in log_file_2.read_text()

    def test_log_levels(self, caplog):
        """Test different log level filtering."""
        logger_name = "test_levels"

        # Create logger with INFO level
        logger = setup_logger(logger_name, log_level="INFO", force_reconfigure=True)

        with caplog.at_level(logging.DEBUG, logger=logger_name):
            logger.propagate = True  # Allow propagation for caplog to capture messages

            # These should be filtered based on logger's level (INFO)
            logger.debug("Debug message - should not appear")
            logger.info("Info message - should appear")
            logger.warning("Warning message - should appear")

        # Check which messages were actually logged
        messages = [record.message for record in caplog.records]
        assert "Debug message - should not appear" not in messages
        assert "Info message - should appear" in messages
        assert "Warning message - should appear" in messages

        # Clean up by resetting propagation
        logger.propagate = False
