#!/usr/bin/env python3
"""
Tests for error detector.
"""

import sys
from pathlib import Path

# Add project to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from models.log_entry import LogEntry, LogLevel
from detectors.error_detector import ErrorDetector


def test_error_detection():
    """Test basic error detection."""
    entries = [
        LogEntry(line_number=1, raw="INFO: Application started", level=LogLevel.INFO),
        LogEntry(line_number=2, raw="ERROR: Something went wrong", level=LogLevel.ERROR),
        LogEntry(line_number=3, raw="INFO: Continuing...", level=LogLevel.INFO),
    ]

    detector = ErrorDetector()
    error_infos, error_logs = detector.analyze(entries)

    assert len(error_infos) == 1
    assert len(error_logs) == 1
    assert error_infos[0].error_type == "GenericError"
    print("test_error_detection: PASSED")


def test_error_classification():
    """Test error classification."""
    entries = [
        LogEntry(line_number=1, raw="AssertionError: Expected True but got False"),
        LogEntry(line_number=2, raw="TimeoutError: Request timed out after 30s"),
        LogEntry(line_number=3, raw="ConnectionError: Failed to connect to server"),
    ]

    detector = ErrorDetector()
    error_infos, _ = detector.analyze(entries)

    assert len(error_infos) == 3
    assert error_infos[0].error_type == "AssertionError"
    assert error_infos[1].error_type == "TimeoutError"
    assert error_infos[2].error_type == "ConnectionError"
    print("test_error_classification: PASSED")


def test_context_extraction():
    """Test error context extraction."""
    entries = [
        LogEntry(line_number=1, raw="INFO: Starting"),
        LogEntry(line_number=2, raw="INFO: Loading config"),
        LogEntry(line_number=3, raw="ERROR: Failed to load config"),
        LogEntry(line_number=4, raw="INFO: Retrying..."),
        LogEntry(line_number=5, raw="INFO: Still failing"),
    ]

    detector = ErrorDetector({"context_lines": 2})
    error_infos, _ = detector.analyze(entries)

    assert len(error_infos) == 1
    assert len(error_infos[0].context_before) == 2
    assert len(error_infos[0].context_after) == 2
    print("test_context_extraction: PASSED")


if __name__ == "__main__":
    test_error_detection()
    test_error_classification()
    test_context_extraction()
    print("\nAll tests passed!")
