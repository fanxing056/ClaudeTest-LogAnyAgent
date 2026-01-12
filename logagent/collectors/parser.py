"""
Log parser for various log formats.

This module provides parsing capabilities for different log formats
including plain text logs and JSON logs.
"""

import re
import json
from datetime import datetime
from typing import Optional

from ..models.log_entry import LogEntry, LogLevel


class LogParser:
    """
    Parser for various log formats.

    Supports:
    - Plain text logs with common patterns
    - JSON formatted logs
    - Automatic format detection
    """

    # Log level patterns
    LOG_LEVEL_PATTERN = re.compile(
        r"\b(DEBUG|INFO|WARN|WARNING|ERROR|FATAL|EXCEPTION|CRITICAL)\b",
        re.IGNORECASE,
    )

    # Timestamp patterns (common formats)
    TIMESTAMP_PATTERNS = [
        re.compile(r"\d{4}-\d{2}-\d{2}[\sT]\d{2}:\d{2}:\d{2}"),  # ISO format
        re.compile(r"\d{2}/\d{2}/\d{4}\s\d{2}:\d{2}:\d{2}"),  # MM/DD/YYYY
        re.compile(r"\d{4}/\d{2}/\d{2}\s\d{2}:\d{2}:\d{2}"),  # YYYY/MM/DD
        re.compile(r"\d{2}-\d{2}-\d{4}\s\d{2}:\d{2}:\d{2}"),  # DD-MM-YYYY
        re.compile(r"\[?\d{2}/\w{3}/\d{4}:\d{2}:\d{2}:\d{2}\s[+\-]\d{4}\]?"),  # Apache format
    ]

    # Module/class name patterns
    MODULE_PATTERNS = [
        re.compile(r"\[([\w\.]+)\]"),  # [module.name]
        re.compile(r"([\w\.]+):"),  # module.name:
        re.compile(r"\(([\w\.]+)\)"),  # (module.name)
    ]

    def __init__(self, encoding: str = "utf-8"):
        """
        Initialize the parser.

        Args:
            encoding: Character encoding for log files
        """
        self.encoding = encoding

    def parse_line(self, line: str, line_num: int) -> LogEntry:
        """
        Parse a single log line.

        Args:
            line: The raw log line
            line_num: Line number in the source file

        Returns:
            LogEntry object with parsed information
        """
        # Try JSON format first
        if line.strip().startswith("{"):
            return self._parse_json_log(line, line_num)

        # Fall back to text log parsing
        return self._parse_text_log(line, line_num)

    def _parse_text_log(self, line: str, line_num: int) -> LogEntry:
        """
        Parse a plain text log line.

        Args:
            line: The raw log line
            line_num: Line number in the source file

        Returns:
            LogEntry object
        """
        # Extract log level
        level = self._extract_log_level(line)

        # Extract timestamp
        timestamp = self._extract_timestamp(line)

        # Extract module name
        module = self._extract_module(line)

        # Extract message (remainder of line after removing common prefixes)
        message = self._extract_message(line)

        return LogEntry(
            line_number=line_num,
            raw=line.rstrip("\n\r"),
            timestamp=timestamp,
            level=level,
            module=module,
            message=message,
        )

    def _parse_json_log(self, line: str, line_num: int) -> LogEntry:
        """
        Parse a JSON formatted log line.

        Args:
            line: The raw log line (JSON string)
            line_num: Line number in the source file

        Returns:
            LogEntry object
        """
        try:
            data = json.loads(line)

            # Extract timestamp
            timestamp = None
            for ts_key in ["timestamp", "time", "@timestamp", "datetime"]:
                if ts_key in data:
                    timestamp = self._parse_timestamp_value(data[ts_key])
                    break

            # Extract level
            level = None
            for level_key in ["level", "severity", "priority"]:
                if level_key in data:
                    level = LogLevel.from_string(str(data[level_key]))
                    break

            # Extract module
            module = data.get("module") or data.get("logger") or data.get("service")

            # Extract message
            message = data.get("message") or data.get("msg") or ""

            # Store extra fields
            extra = {k: v for k, v in data.items() if k not in ["timestamp", "time", "@timestamp", "datetime", "level", "severity", "priority", "module", "logger", "service", "message", "msg"]}

            return LogEntry(
                line_number=line_num,
                raw=line.rstrip("\n\r"),
                timestamp=timestamp,
                level=level,
                module=module,
                message=message,
                extra=extra,
            )

        except json.JSONDecodeError:
            # Not valid JSON, fall back to text parsing
            return self._parse_text_log(line, line_num)

    def _extract_log_level(self, line: str) -> Optional[LogLevel]:
        """Extract log level from a log line."""
        match = self.LOG_LEVEL_PATTERN.search(line)
        if match:
            return LogLevel.from_string(match.group(1))
        return None

    def _extract_timestamp(self, line: str) -> Optional[datetime]:
        """Extract timestamp from a log line."""
        for pattern in self.TIMESTAMP_PATTERNS:
            match = pattern.search(line)
            if match:
                timestamp_str = match.group(0)
                return self._parse_timestamp_value(timestamp_str)
        return None

    def _parse_timestamp_value(self, value: any) -> Optional[datetime]:
        """Parse a timestamp value into a datetime object."""
        if isinstance(value, datetime):
            return value

        if isinstance(value, (int, float)):
            # Unix timestamp
            try:
                return datetime.fromtimestamp(value)
            except (ValueError, OSError):
                return None

        if isinstance(value, str):
            # Try various formats
            formats = [
                "%Y-%m-%d %H:%M:%S",
                "%Y-%m-%dT%H:%M:%S",
                "%Y-%m-%d %H:%M:%S.%f",
                "%Y-%m-%dT%H:%M:%S.%f",
                "%Y-%m-%dT%H:%M:%S.%fZ",
                "%Y-%m-%dT%H:%M:%S%z",
                "%d/%m/%Y %H:%M:%S",
                "%Y/%m/%d %H:%M:%S",
                "%d-%m-%Y %H:%M:%S",
                "%d/%b/%Y:%H:%M:%S %z",
            ]

            for fmt in formats:
                try:
                    return datetime.strptime(value, fmt)
                except ValueError:
                    continue

        return None

    def _extract_module(self, line: str) -> Optional[str]:
        """Extract module name from a log line."""
        for pattern in self.MODULE_PATTERNS:
            match = pattern.search(line)
            if match:
                return match.group(1)
        return None

    def _extract_message(self, line: str) -> str:
        """
        Extract the message portion from a log line.

        Removes common prefixes like timestamp, level, module, etc.
        """
        message = line.strip()

        # Remove timestamp patterns
        for pattern in self.TIMESTAMP_PATTERNS:
            message = pattern.sub("", message).strip()

        # Remove module patterns
        for pattern in self.MODULE_PATTERNS:
            message = pattern.sub("", message).strip()

        # Remove log level
        message = self.LOG_LEVEL_PATTERN.sub("", message).strip()

        # Remove common separators
        message = re.sub(r"^[\s\[\]\-:|]+", "", message).strip()

        return message
