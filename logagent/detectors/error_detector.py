"""
Error detector for identifying errors in logs.

This module provides functionality to detect and classify errors in log entries.
"""

import uuid
from typing import List, Tuple

from ..core.exceptions import AnalysisError
from ..models.log_entry import LogEntry, LogLevel
from ..models.error_info import ErrorInfo
from ..core.base import BaseAnalyzer


class ErrorDetector(BaseAnalyzer):
    """
    Detects errors in log entries.

    Identifies:
    - Error-level log entries
    - Log entries containing error keywords
    - Exception patterns
    - Failed assertions
    """

    # Default error keywords
    DEFAULT_ERROR_KEYWORDS = [
        "ERROR",
        "FATAL",
        "EXCEPTION",
        "CRITICAL",
        "FAILED",
        "FAILURE",
        "TIMEOUT",
        "REJECTED",
        "ABORTED",
        "PANIC",
    ]

    def __init__(self, config: dict = None):
        """
        Initialize the error detector.

        Args:
            config: Configuration dictionary with keys:
                - error_keywords: List of error keywords to look for
                - context_lines: Number of context lines to extract
                - ignore_patterns: List of patterns to ignore
        """
        # Initialize attributes before calling super().__init__() to avoid issues with validate()
        config = config or {}
        self.error_keywords = config.get("error_keywords", self.DEFAULT_ERROR_KEYWORDS)
        self.context_lines = config.get("context_lines", 10)
        self.ignore_patterns = config.get("ignore_patterns", [])
        super().__init__(config)

    def validate(self) -> bool:
        """Validate the detector configuration."""
        if self.context_lines < 0:
            raise ValueError("context_lines must be non-negative")
        return True

    def analyze(self, log_entries: List[LogEntry]) -> Tuple[List[ErrorInfo], List[LogEntry]]:
        """
        Detect errors in log entries.

        Args:
            log_entries: List of LogEntry objects to analyze

        Returns:
            Tuple of (list of ErrorInfo, list of error LogEntry)
        """
        error_logs = []
        error_infos = []

        for idx, entry in enumerate(log_entries):
            if self._is_error(entry):
                error_logs.append(entry)

                # Extract context
                context_before, context_after = self._extract_context(
                    log_entries, idx, self.context_lines
                )

                error_info = ErrorInfo(
                    error_id=str(uuid.uuid4()),
                    log_entry_index=idx,
                    error_type=self._classify_error(entry),
                    error_message=entry.message or entry.raw,
                    context_before=[e.raw for e in context_before],
                    context_after=[e.raw for e in context_after],
                    occurrence_time=entry.timestamp,
                    module=entry.module,
                )
                error_infos.append(error_info)

        return error_infos, error_logs

    def _is_error(self, entry: LogEntry) -> bool:
        """
        Check if a log entry represents an error.

        Args:
            entry: LogEntry to check

        Returns:
            True if the entry is an error
        """
        # Check log level
        if entry.is_error():
            return True

        # Check error keywords
        raw_upper = entry.raw.upper()
        for keyword in self.error_keywords:
            if keyword.upper() in raw_upper:
                # Check ignore patterns
                ignored = False
                for pattern in self.ignore_patterns:
                    if pattern.lower() in entry.raw.lower():
                        ignored = True
                        break
                if not ignored:
                    return True

        return False

    def _classify_error(self, entry: LogEntry) -> str:
        """
        Classify the error type.

        Args:
            entry: LogEntry to classify

        Returns:
            Error type string
        """
        raw = entry.raw.upper()

        # Exception/Throwable types
        if "ASSERTION" in raw or "ASSERT" in raw:
            return "AssertionError"
        elif "NULL POINTER" in raw or "NULLPOINTER" in raw or "NONE" in raw:
            return "NullPointerError"
        elif "TIMEOUT" in raw:
            return "TimeoutError"
        elif "CONNECTION" in raw or "NETWORK" in raw or "CONN" in raw:
            return "ConnectionError"
        elif "FILE NOT FOUND" in raw or "NO SUCH FILE" in raw:
            return "FileNotFoundError"
        elif "PERMISSION" in raw or "UNAUTHORIZED" in raw or "FORBIDDEN" in raw:
            return "PermissionError"
        elif "VALUE ERROR" in raw or "INVALID" in raw:
            return "ValueError"
        elif "TYPE ERROR" in raw:
            return "TypeError"
        elif "KEY ERROR" in raw or "KEY NOT FOUND" in raw:
            return "KeyError"
        elif "INDEX" in raw and "OUT OF RANGE" in raw:
            return "IndexError"
        elif "MEMORY" in raw or "OUT OF MEMORY" in raw:
            return "MemoryError"
        elif "IMPORT" in raw or "MODULE" in raw:
            return "ImportError"
        elif "SYNTAX" in raw:
            return "SyntaxError"
        elif "DATABASE" in raw or "DB" in raw or "SQL" in raw:
            return "DatabaseError"
        elif "HTTP" in raw or ("STATUS" in raw and "40" in raw):
            return "HTTPError"
        else:
            return "GenericError"

    def _extract_context(
        self, log_entries: List[LogEntry], error_index: int, context_lines: int
    ) -> Tuple[List[LogEntry], List[LogEntry]]:
        """
        Extract context around an error.

        Args:
            log_entries: All log entries
            error_index: Index of the error entry
            context_lines: Number of context lines to extract

        Returns:
            Tuple of (context_before, context_after)
        """
        start = max(0, error_index - context_lines)
        end = min(len(log_entries), error_index + context_lines + 1)

        context_before = log_entries[start:error_index]
        context_after = log_entries[error_index + 1:end]

        return context_before, context_after
