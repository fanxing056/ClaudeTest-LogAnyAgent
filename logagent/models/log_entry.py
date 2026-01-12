"""
Log entry data models.

This module defines the data structures for representing log entries.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, Dict, Any
from enum import Enum


class LogLevel(Enum):
    """
    Enumeration of log levels.

    Supports common log levels across different logging frameworks.
    """

    DEBUG = "DEBUG"
    INFO = "INFO"
    WARN = "WARN"
    WARNING = "WARNING"
    ERROR = "ERROR"
    FATAL = "FATAL"
    EXCEPTION = "EXCEPTION"
    CRITICAL = "CRITICAL"

    @classmethod
    def from_string(cls, level_str: str) -> "LogLevel":
        """
        Create a LogLevel from a string.

        Args:
            level_str: String representation of log level

        Returns:
            Corresponding LogLevel enum value

        Examples:
            >>> LogLevel.from_string("error")
            <LogLevel.ERROR: 'ERROR'>
            >>> LogLevel.from_string("Info")
            <LogLevel.INFO: 'INFO'>
        """
        level_map = {
            "debug": cls.DEBUG,
            "info": cls.INFO,
            "warn": cls.WARN,
            "warning": cls.WARNING,
            "error": cls.ERROR,
            "fatal": cls.FATAL,
            "exception": cls.EXCEPTION,
            "critical": cls.CRITICAL,
        }
        return level_map.get(level_str.lower(), cls.INFO)

    def is_error(self) -> bool:
        """
        Check if this log level represents an error.

        Returns:
            True if this is an error-level log
        """
        return self in [self.ERROR, self.FATAL, self.EXCEPTION, self.CRITICAL]

    def __lt__(self, other: "LogLevel") -> bool:
        """Compare log levels by severity."""
        order = [
            self.DEBUG,
            self.INFO,
            self.WARN,
            self.WARNING,
            self.ERROR,
            self.EXCEPTION,
            self.FATAL,
            self.CRITICAL,
        ]
        return order.index(self) < order.index(other)


@dataclass
class LogEntry:
    """
    Represents a single log entry.

    Attributes:
        line_number: The line number in the original log file
        raw: The raw log line as it appeared in the file
        timestamp: Timestamp when the log was created (if available)
        level: The log level (DEBUG, INFO, ERROR, etc.)
        module: The module or component that generated the log
        message: The log message content
        extra: Additional fields from structured logs (JSON, etc.)
    """

    line_number: int
    raw: str
    timestamp: Optional[datetime] = None
    level: Optional[LogLevel] = None
    module: Optional[str] = None
    message: str = ""
    extra: Dict[str, Any] = field(default_factory=dict)

    def is_error(self) -> bool:
        """
        Check if this log entry represents an error.

        Returns:
            True if the log level indicates an error
        """
        return self.level and self.level.is_error()

    def to_dict(self) -> Dict[str, Any]:
        """
        Convert the log entry to a dictionary.

        Returns:
            Dictionary representation of the log entry
        """
        return {
            "line_number": self.line_number,
            "raw": self.raw,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
            "level": self.level.value if self.level else None,
            "module": self.module,
            "message": self.message,
            "extra": self.extra,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "LogEntry":
        """
        Create a LogEntry from a dictionary.

        Args:
            data: Dictionary containing log entry data

        Returns:
            A new LogEntry instance
        """
        timestamp = data.get("timestamp")
        if timestamp and isinstance(timestamp, str):
            from datetime import datetime
            timestamp = datetime.fromisoformat(timestamp)

        level = data.get("level")
        if level and isinstance(level, str):
            level = LogLevel.from_string(level)

        return cls(
            line_number=data["line_number"],
            raw=data["raw"],
            timestamp=timestamp,
            level=level,
            module=data.get("module"),
            message=data.get("message", ""),
            extra=data.get("extra", {}),
        )
