"""
Logging configuration for the application
"""

import logging
import sys
from typing import Optional

from config.settings import settings


def setup_logger(
    name: str = __name__,
    log_level: Optional[str] = None,
    log_file: Optional[str] = None,
    format_string: Optional[str] = None,
    force_reconfigure: bool = False,
) -> logging.Logger:  # Added force_reconfigure
    """
    Configure and return a logger instance

    Args:
        name: Logger name (typically __name__ from calling module)
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Optional file path for file logging
        format_string: Optional custom format string.
        force_reconfigure: If True, existing handlers
        will be removed and re-added.

    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)

    # If the logger is already configured and we're not forcing a re-configuration, return it.
    if logger.handlers and not force_reconfigure:
        return logger

    # Use provided values or fall back to config defaults
    log_level = log_level or settings.LOG_LEVEL
    format_string = format_string or settings.LOG_FORMAT

    # Set log level
    logger.setLevel(getattr(logging, log_level.upper()))

    # Remove any existing handlers to ensure a clean setup
    for handler in list(logger.handlers):
        logger.removeHandler(handler)
        handler.close()  # Important to close file handlers

    # Create formatter
    formatter = logging.Formatter(format_string)

    # Console handler (always added)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # File handler (if log_file specified)
    if log_file:
        try:
            file_handler = logging.FileHandler(log_file, encoding="utf-8")
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)
        except (IOError, PermissionError) as e:
            logging.warning(f"Could not create file handler for {log_file}: {e}")

    # Prevent propagation to the root logger to avoid duplicate messages in the console.
    logger.propagate = False

    return logger


def get_logger(name: str = "app") -> logging.Logger:  # Default to 'app' for general use
    """
    Quick access function to get a configured logger

    Args:
        name: Logger name

    Returns:
        Configured logger instance
    """
    return setup_logger(name)


# Example usage and demonstration
class LoggerDemo:
    """Demonstration class for logger usage"""

    def __init__(self):
        self.logger = setup_logger(__name__)

    def demonstrate_logging(self):
        """Demonstrate different log levels"""
        self.logger.debug("This is a DEBUG message - detailed information")
        self.logger.info("This is an INFO message - general information")
        self.logger.warning("This is a WARNING message - something unexpected happened")
        self.logger.error("This is an ERROR message - something went wrong")
        self.logger.critical("This is a CRITICAL message - serious error")


# Pre-configured loggers for common use cases
def get_database_logger() -> logging.Logger:
    """Get a logger pre-configured for database operations"""
    return setup_logger(
        "app.database",
        format_string="%(asctime)s - DATABASE - %(levelname)s - %(message)s",
    )


def get_ui_logger() -> logging.Logger:
    """Get a logger pre-configured for UI operations"""
    return setup_logger(
        "app.ui", format_string="%(asctime)s - UI - %(levelname)s - %(message)s"
    )


def get_service_logger() -> logging.Logger:
    """Get a logger pre-configured for service operations"""
    return setup_logger(
        "app.service",
        format_string="%(asctime)s - SERVICE - %(levelname)s - %(message)s",
    )


if __name__ == "__main__":
    # Test the logger configuration
    print("=== Testing Logger Configuration ===")

    # Test basic logger
    test_logger = setup_logger("test_logger")
    test_logger.info("✅ Basic logger configuration works!")

    # Test different log levels
    test_logger.debug("Debug message")
    test_logger.info("Info message")
    test_logger.warning("Warning message")
    test_logger.error("Error message")

    # Test specialized loggers
    db_logger = get_database_logger()
    db_logger.info("Database operation completed")

    ui_logger = get_ui_logger()
    ui_logger.info("User interface updated")

    # Test logger demo
    demo = LoggerDemo()
    demo.demonstrate_logging()

    print("✅ All logger tests completed successfully!")
