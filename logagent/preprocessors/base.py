"""
Base classes for log preprocessors.

This module defines the abstract base class for all preprocessors.
"""

from abc import abstractmethod
from typing import List, Any

from ..core.base import BaseProcessor
from ..models.log_entry import LogEntry


class BasePreprocessor(BaseProcessor):
    """
    Abstract base class for log preprocessors.

    All preprocessors must inherit from this class and implement
    the process method.
    """

    @abstractmethod
    def process(self, log_entries: List[LogEntry]) -> Any:
        """
        Process the log entries.

        Args:
            log_entries: List of LogEntry objects to process

        Returns:
            Processed log entries or transformed data

        Raises:
            ProcessingError: If processing fails
        """
        pass
