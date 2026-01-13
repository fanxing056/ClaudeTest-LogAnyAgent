"""
Log normalizer for standardizing log entries.

This module provides functionality to normalize log entries to a
standard format.
"""

from typing import List

from ..core.exceptions import ProcessingError
from ..models.log_entry import LogEntry, LogLevel
from .base import BasePreprocessor


class LogNormalizer(BasePreprocessor):
    """
    Normalizes log entries to a standard format.

    Ensures all log entries have consistent field values and formats.
    """

    def __init__(self, config: dict = None):
        """
        Initialize the normalizer.

        Args:
            config: Configuration dictionary with keys:
                - default_level: Default log level for entries without one
                - normalize_timestamps: Whether to normalize timestamps
                - strip_whitespace: Whether to strip whitespace from messages
        """
        # Initialize attributes before calling super().__init__() to avoid issues with validate()
        config = config or {}
        self.default_level = config.get("default_level", "INFO")
        self.normalize_timestamps = config.get("normalize_timestamps", True)
        self.strip_whitespace = config.get("strip_whitespace", True)
        super().__init__(config)

    def validate(self) -> bool:
        """Validate the normalizer configuration."""
        return True

    def process(self, log_entries: List[LogEntry]) -> List[LogEntry]:
        """
        Normalize a list of log entries.

        Args:
            log_entries: List of LogEntry objects to normalize

        Returns:
            List of normalized LogEntry objects
        """
        normalized = []

        for entry in log_entries:
            try:
                normalized_entry = self._normalize_entry(entry)
                normalized.append(normalized_entry)
            except Exception as e:
                raise ProcessingError(f"Failed to normalize entry at line {entry.line_number}: {e}")

        return normalized

    def _normalize_entry(self, entry: LogEntry) -> LogEntry:
        """
        Normalize a single log entry.

        Args:
            entry: LogEntry to normalize

        Returns:
            Normalized LogEntry
        """
        # Ensure level is set
        if not entry.level:
            entry.level = self._guess_level(entry.raw)

        # Strip whitespace from message
        if self.strip_whitespace:
            entry.message = entry.message.strip()

        # Strip whitespace from raw log
        if self.strip_whitespace:
            entry.raw = entry.raw.rstrip("\r\n")

        return entry

    def _guess_level(self, raw_log: str) -> LogLevel:
        """
        Guess the log level from the raw log content.

        Args:
            raw_log: The raw log string

        Returns:
            Guessed LogLevel
        """
        raw_upper = raw_log.upper()

        if any(keyword in raw_upper for keyword in ["ERROR", "EXCEPTION", "EXCEPT"]):
            return LogLevel.ERROR
        elif any(keyword in raw_upper for keyword in ["FATAL", "CRITICAL"]):
            return LogLevel.FATAL
        elif "WARN" in raw_upper:
            return LogLevel.WARN
        elif "DEBUG" in raw_upper:
            return LogLevel.DEBUG
        else:
            return LogLevel.from_string(self.default_level)
