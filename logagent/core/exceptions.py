"""
Custom exceptions for LogAnyAgent.

This module defines all custom exception types used throughout the system.
"""


class LogAnyAgentError(Exception):
    """
    Base exception class for all LogAnyAgent errors.

    All custom exceptions inherit from this class.
    """

    def __init__(self, message: str, details: dict = None):
        """
        Initialize the exception.

        Args:
            message: Error message
            details: Additional error details
        """
        self.message = message
        self.details = details or {}
        super().__init__(self.message)

    def __str__(self) -> str:
        """Return string representation of the error."""
        if self.details:
            return f"{self.message} - Details: {self.details}"
        return self.message


class CollectionError(LogAnyAgentError):
    """
    Exception raised when data collection fails.

    This can occur when:
    - A file doesn't exist
    - A network request fails
    - Data source is inaccessible
    """

    pass


class ProcessingError(LogAnyAgentError):
    """
    Exception raised when data processing fails.

    This can occur when:
    - Data format is invalid
    - Preprocessing steps fail
    - Transformation errors occur
    """

    pass


class AnalysisError(LogAnyAgentError):
    """
    Exception raised when analysis fails.

    This can occur when:
    - LLM API calls fail
    - Analysis pipeline errors
    - Invalid analysis results
    """

    pass


class LLMError(LogAnyAgentError):
    """
    Exception raised when LLM operations fail.

    This can occur when:
    - API key is invalid
    - Model is unavailable
    - Rate limits are exceeded
    - Network errors occur
    """

    pass


class ConfigurationError(LogAnyAgentError):
    """
    Exception raised when configuration is invalid.

    This can occur when:
    - Required config values are missing
    - Config values are invalid
    - Config file cannot be loaded
    """

    pass


class TaskError(LogAnyAgentError):
    """
    Exception raised when task operations fail.

    This can occur when:
    - Task execution fails
    - Task scheduling errors
    - Task state inconsistencies
    """

    pass
