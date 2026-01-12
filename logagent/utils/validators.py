"""
Validation utilities.

This module provides common validation functions.
"""

import re
from pathlib import Path
from typing import Optional, List


def validate_file_path(file_path: str, must_exist: bool = True) -> bool:
    """
    Validate a file path.

    Args:
        file_path: Path to validate
        must_exist: Whether the file must exist

    Returns:
        True if valid
    """
    try:
        path = Path(file_path)

        if must_exist and not path.exists():
            return False

        if must_exist and not path.is_file():
            return False

        return True

    except (OSError, ValueError):
        return False


def validate_directory_path(dir_path: str, must_exist: bool = True) -> bool:
    """
    Validate a directory path.

    Args:
        dir_path: Path to validate
        must_exist: Whether the directory must exist

    Returns:
        True if valid
    """
    try:
        path = Path(dir_path)

        if must_exist and not path.exists():
            return False

        if must_exist and not path.is_dir():
            return False

        return True

    except (OSError, ValueError):
        return False


def validate_email(email: str) -> bool:
    """
    Validate an email address.

    Args:
        email: Email address to validate

    Returns:
        True if valid
    """
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return re.match(pattern, email) is not None


def validate_url(url: str) -> bool:
    """
    Validate a URL.

    Args:
        url: URL to validate

    Returns:
        True if valid
    """
    pattern = r"^https?://[^\s/$.?#].[^\s]*$"
    return re.match(pattern, url) is not None


def validate_api_key(api_key: str) -> bool:
    """
    Validate an API key format.

    Args:
        api_key: API key to validate

    Returns:
        True if appears valid
    """
    # Basic validation - should be non-empty and reasonable length
    if not api_key or len(api_key) < 10:
        return False
    return True


def validate_log_level(level: str) -> bool:
    """
    Validate a log level string.

    Args:
        level: Log level to validate

    Returns:
        True if valid
    """
    valid_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
    return level.upper() in valid_levels


def validate_positive_int(value: int) -> bool:
    """
    Validate a positive integer.

    Args:
        value: Value to validate

    Returns:
        True if positive
    """
    return isinstance(value, int) and value > 0


def validate_range(value: int, min_val: int, max_val: int) -> bool:
    """
    Validate a value is within a range.

    Args:
        value: Value to validate
        min_val: Minimum value (inclusive)
        max_val: Maximum value (inclusive)

    Returns:
        True if within range
    """
    return min_val <= value <= max_val


def validate_choices(value: str, choices: List[str]) -> bool:
    """
    Validate a value is in the list of choices.

    Args:
        value: Value to validate
        choices: List of valid choices

    Returns:
        True if value is in choices
    """
    return value in choices


def validate_regex(value: str, pattern: str) -> bool:
    """
    Validate a value matches a regex pattern.

    Args:
        value: Value to validate
        pattern: Regex pattern

    Returns:
        True if matches
    """
    try:
        return re.match(pattern, value) is not None
    except re.error:
        return False


class ValidationErrors:
    """Collection of validation errors."""

    def __init__(self):
        self.errors = []

    def add(self, field: str, message: str) -> None:
        """Add a validation error."""
        self.errors.append({"field": field, "message": message})

    def has_errors(self) -> bool:
        """Check if there are any errors."""
        return len(self.errors) > 0

    def get_messages(self) -> List[str]:
        """Get all error messages."""
        return [f"{e['field']}: {e['message']}" for e in self.errors]

    def __str__(self) -> str:
        """String representation of errors."""
        return "; ".join(self.get_messages())
