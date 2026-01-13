"""
Log segmenter for splitting logs into segments.

This module provides functionality to segment logs by various criteria.
"""

import re
from typing import List, Dict, Any

from ..core.exceptions import ProcessingError
from ..models.log_entry import LogEntry
from .base import BasePreprocessor


class LogSegmenter(BasePreprocessor):
    """
    Segments logs into groups based on various criteria.

    Supported segmentation methods:
    - By log level (errors, warnings, info, debug)
    - By test case (for test logs)
    - By time period
    """

    def __init__(self, config: dict = None):
        """
        Initialize the segmenter.

        Args:
            config: Configuration dictionary
        """
        # Initialize attributes before calling super().__init__() to avoid issues with validate()
        config = config or {}
        self.segment_by = config.get("segment_by", "level")
        super().__init__(config)

    def validate(self) -> bool:
        """Validate the segmenter configuration."""
        valid_methods = ["level", "test_case", "module"]
        if self.segment_by not in valid_methods:
            raise ValueError(f"Invalid segment_by: {self.segment_by}. Must be one of {valid_methods}")
        return True

    def process(self, log_entries: List[LogEntry]) -> Any:
        """
        Segment log entries.

        Args:
            log_entries: List of LogEntry objects to segment

        Returns:
            Segmented data (format depends on segment_by setting)
        """
        if self.segment_by == "level":
            return self._segment_by_level(log_entries)
        elif self.segment_by == "test_case":
            return self._segment_by_test_case(log_entries)
        elif self.segment_by == "module":
            return self._segment_by_module(log_entries)

        return log_entries

    def _segment_by_level(self, log_entries: List[LogEntry]) -> Dict[str, List[LogEntry]]:
        """
        Segment log entries by their level.

        Args:
            log_entries: List of LogEntry objects

        Returns:
            Dictionary with keys: errors, warnings, info, debug
        """
        segments = {
            "errors": [],
            "warnings": [],
            "info": [],
            "debug": [],
            "other": [],
        }

        for entry in log_entries:
            if entry.is_error():
                segments["errors"].append(entry)
            elif entry.level and "WARN" in entry.level.value:
                segments["warnings"].append(entry)
            elif entry.level and "DEBUG" in entry.level.value:
                segments["debug"].append(entry)
            elif entry.level and "INFO" in entry.level.value:
                segments["info"].append(entry)
            else:
                segments["other"].append(entry)

        return segments

    def _segment_by_test_case(self, log_entries: List[LogEntry]) -> List[Dict[str, Any]]:
        """
        Segment log entries by test case.

        Detects test case boundaries based on common patterns.

        Args:
            log_entries: List of LogEntry objects

        Returns:
            List of test case segments with metadata
        """
        segments = []
        current_segment = None

        # Common test case start patterns
        test_start_patterns = [
            re.compile(r"test case started:?\s*(.+)", re.IGNORECASE),
            re.compile(r"running test:?\s*(.+)", re.IGNORECASE),
            re.compile(r"test\s+(.+)\s+started", re.IGNORECASE),
            re.compile(r"\[TEST\]\s+(.+)", re.IGNORECASE),
            re.compile(r"---\s+(.+)\s+---", re.IGNORECASE),
        ]

        for entry in log_entries:
            # Check if this entry starts a new test case
            test_name = None
            for pattern in test_start_patterns:
                match = pattern.search(entry.raw)
                if match:
                    test_name = match.group(1).strip()
                    break

            if test_name:
                # Save previous segment
                if current_segment:
                    segments.append(current_segment)

                # Start new segment
                current_segment = {
                    "test_name": test_name,
                    "entries": [entry],
                    "start_line": entry.line_number,
                    "has_errors": False,
                }
            elif current_segment:
                # Add to current segment
                current_segment["entries"].append(entry)
                if entry.is_error():
                    current_segment["has_errors"] = True
            else:
                # Entries before first test case
                if not segments:
                    segments.append({
                        "test_name": "Pre-test logs",
                        "entries": [entry],
                        "start_line": entry.line_number,
                        "has_errors": entry.is_error(),
                    })
                else:
                    segments[0]["entries"].append(entry)
                    if entry.is_error():
                        segments[0]["has_errors"] = True

        # Save last segment
        if current_segment:
            segments.append(current_segment)

        return segments

    def _segment_by_module(self, log_entries: List[LogEntry]) -> Dict[str, List[LogEntry]]:
        """
        Segment log entries by module.

        Args:
            log_entries: List of LogEntry objects

        Returns:
            Dictionary mapping module names to log entries
        """
        segments = {}

        for entry in log_entries:
            module = entry.module or "Unknown"
            if module not in segments:
                segments[module] = []
            segments[module].append(entry)

        return segments
