#!/usr/bin/env python3
"""
Tests for log entry models.
"""

import sys
from pathlib import Path
from datetime import datetime

# Add project to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from models.log_entry import LogEntry, LogLevel


def test_log_level_from_string():
    """Test LogLevel from string conversion."""
    assert LogLevel.from_string("error") == LogLevel.ERROR
    assert LogLevel.from_string("INFO") == LogLevel.INFO
    assert LogLevel.from_string("Warn") == LogLevel.WARN
    print("test_log_level_from_string: PASSED")


def test_log_level_is_error():
    """Test LogLevel is_error method."""
    assert LogLevel.ERROR.is_error() is True
    assert LogLevel.FATAL.is_error() is True
    assert LogLevel.INFO.is_error() is False
    print("test_log_level_is_error: PASSED")


def test_log_entry_creation():
    """Test LogEntry creation."""
    entry = LogEntry(
        line_number=1,
        raw="2024-01-15 10:30:00 ERROR [main] Something went wrong",
        timestamp=datetime(2024, 1, 15, 10, 30, 0),
        level=LogLevel.ERROR,
        module="main",
        message="Something went wrong",
    )

    assert entry.line_number == 1
    assert entry.level == LogLevel.ERROR
    assert entry.is_error() is True
    print("test_log_entry_creation: PASSED")


def test_log_entry_to_dict():
    """Test LogEntry to_dict conversion."""
    entry = LogEntry(
        line_number=1,
        raw="ERROR: Test error",
        level=LogLevel.ERROR,
        message="Test error",
    )

    data = entry.to_dict()
    assert data["line_number"] == 1
    assert data["level"] == "ERROR"
    assert data["message"] == "Test error"
    print("test_log_entry_to_dict: PASSED")


def test_log_entry_from_dict():
    """Test LogEntry from_dict creation."""
    data = {
        "line_number": 1,
        "raw": "ERROR: Test error",
        "level": "ERROR",
        "message": "Test error",
        "timestamp": None,
        "module": None,
        "extra": {},
    }

    entry = LogEntry.from_dict(data)
    assert entry.line_number == 1
    assert entry.level == LogLevel.ERROR
    assert entry.message == "Test error"
    print("test_log_entry_from_dict: PASSED")


if __name__ == "__main__":
    test_log_level_from_string()
    test_log_level_is_error()
    test_log_entry_creation()
    test_log_entry_to_dict()
    test_log_entry_from_dict()
    print("\nAll tests passed!")
