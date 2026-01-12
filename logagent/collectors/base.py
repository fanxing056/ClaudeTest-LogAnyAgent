"""
Base classes for log collectors.

This module defines the abstract base class for all log collectors.
"""

from abc import abstractmethod
from typing import List

from ..core.base import BaseCollector
from ..models.log_entry import LogEntry


class BaseLogCollector(BaseCollector):
    """
    Abstract base class for log collectors.

    All log collectors must inherit from this class and implement
    the collect method.
    """

    @abstractmethod
    def collect(self, source: str) -> List[LogEntry]:
        """
        Collect logs from the specified source.

        Args:
            source: The source to collect logs from (file path, URL, etc.)

        Returns:
            List of LogEntry objects representing the collected logs

        Raises:
            CollectionError: If collection fails
        """
        pass

    def validate(self) -> bool:
        """
        Validate the collector configuration.

        Returns:
            True if configuration is valid
        """
        return True
