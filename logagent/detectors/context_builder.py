"""
Context builder for error context.

This module provides functionality to build context around errors.
"""

from typing import List, Tuple, Dict, Any

from ..models.log_entry import LogEntry
from ..models.error_info import ErrorInfo


class ContextBuilder:
    """
    Builds context information for errors.

    Provides:
    - Before/after context
    - Related log entries
    - Timeline reconstruction
    """

    def __init__(self, config: dict = None):
        """
        Initialize the context builder.

        Args:
            config: Configuration dictionary with keys:
                - context_lines: Number of context lines to include
                - include_related: Whether to include related entries
        """
        self.context_lines = config.get("context_lines", 10) if config else 10
        self.include_related = config.get("include_related", True) if config else True

    def build_error_context(
        self, log_entries: List[LogEntry], error_index: int
    ) -> Dict[str, Any]:
        """
        Build context for an error at the given index.

        Args:
            log_entries: All log entries
            error_index: Index of the error entry

        Returns:
            Dictionary with context information
        """
        error_entry = log_entries[error_index]

        context = {
            "before": self._get_before_context(log_entries, error_index),
            "after": self._get_after_context(log_entries, error_index),
            "related": self._get_related_entries(log_entries, error_index) if self.include_related else [],
            "error_entry": error_entry,
            "timeline": self._build_timeline(log_entries, error_index),
        }

        return context

    def _get_before_context(
        self, log_entries: List[LogEntry], error_index: int
    ) -> List[LogEntry]:
        """Get entries before the error."""
        start = max(0, error_index - self.context_lines)
        return log_entries[start:error_index]

    def _get_after_context(
        self, log_entries: List[LogEntry], error_index: int
    ) -> List[LogEntry]:
        """Get entries after the error."""
        end = min(len(log_entries), error_index + self.context_lines + 1)
        return log_entries[error_index + 1:end]

    def _get_related_entries(
        self, log_entries: List[LogEntry], error_index: int
    ) -> List[LogEntry]:
        """Get entries related to the error."""
        error_entry = log_entries[error_index]
        related = []

        # Find entries from the same module
        if error_entry.module:
            for i, entry in enumerate(log_entries):
                if entry.module == error_entry.module and i != error_index:
                    related.append(entry)

        return related

    def _build_timeline(
        self, log_entries: List[LogEntry], error_index: int
    ) -> List[Dict[str, Any]]:
        """
        Build a timeline leading up to the error.

        Returns entries in the order they occurred.
        """
        start = max(0, error_index - self.context_lines)
        end = min(len(log_entries), error_index + 5)

        timeline = []
        for i in range(start, end):
            entry = log_entries[i]
            timeline.append({
                "index": i,
                "timestamp": entry.timestamp,
                "level": entry.level.value if entry.level else None,
                "module": entry.module,
                "message": entry.message[:100] if entry.message else entry.raw[:100],
                "is_error": entry.is_error(),
            })

        return timeline
