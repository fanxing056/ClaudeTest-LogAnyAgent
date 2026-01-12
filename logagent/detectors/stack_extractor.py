"""
Stack trace extractor for parsing error stacks.

This module provides functionality to extract stack traces from log entries.
"""

import re
from typing import Optional, List

from ..models.error_info import ErrorStack


class StackExtractor:
    """
    Extracts stack trace information from log lines.

    Supports parsing stack traces from:
    - Python (Traceback)
    - Java (Exception)
    - JavaScript (Error stack)
    - Generic stack formats
    """

    # Stack trace patterns
    STACK_PATTERNS = {
        "python": [
            re.compile(r"Traceback \(most recent call last\):"),
            re.compile(r'File\s+"([^"]+)",\s+line\s+(\d+)'),
            re.compile(r"\s+([\w\.]+)\(\)"),
        ],
        "java": [
            re.compile(r"Exception in thread"),
            re.compile(r"at\s+([\w\.]+)\.([\w]+)\([^:]+:(\d+)\)"),
            re.compile(r"Caused by:\s+([\w\.]+)"),
        ],
        "javascript": [
            re.compile(r"at\s+([\w\.]+)\s+\([^:]+:(\d+)"),
            re.compile(r"([\w\.]+)@([^:]+):(\d+)"),
        ],
    }

    def __init__(self):
        """Initialize the stack extractor."""
        self.detected_language = None

    def extract(self, log_lines: List[str]) -> Optional[ErrorStack]:
        """
        Extract stack trace from log lines.

        Args:
            log_lines: List of log lines to search

        Returns:
            ErrorStack object if a stack trace is found, None otherwise
        """
        # Try to detect and parse each language format
        for language in ["python", "java", "javascript"]:
            stack = self._extract_stack(log_lines, language)
            if stack:
                return stack

        # Try generic extraction
        return self._extract_generic(log_lines)

    def _extract_stack(self, log_lines: List[str], language: str) -> Optional[ErrorStack]:
        """
        Extract stack trace for a specific language.

        Args:
            log_lines: List of log lines
            language: Language to parse for

        Returns:
            ErrorStack if found, None otherwise
        """
        patterns = self.STACK_PATTERNS.get(language, [])
        if not patterns:
            return None

        stack = ErrorStack()
        found_start = False
        frames = []
        exception_type = None
        exception_message = None

        for i, line in enumerate(log_lines):
            line_stripped = line.strip()

            # Look for stack trace start
            if not found_start:
                if patterns[0].search(line):
                    found_start = True
                    self.detected_language = language
                continue

            # Extract frames
            if language == "python":
                # File "path", line N
                frame_match = re.search(r'File\s+"([^"]+)",\s+line\s+(\d+)', line)
                if frame_match:
                    frames.append(f"{frame_match.group(1)}:{frame_match.group(2)}")
                # Exception type and message
                exc_match = re.search(r"^(\w+(?:Error|Exception)):\s*(.+)$", line_stripped)
                if exc_match:
                    exception_type = exc_match.group(1)
                    exception_message = exc_match.group(2)

            elif language == "java":
                # at package.Class.method(File:line)
                frame_match = re.search(r"at\s+([\w\.]+)\.([\w]+)\([^:]+:(\d+)\)", line)
                if frame_match:
                    frames.append(f"{frame_match.group(1)}.{frame_match.group(2)}:{frame_match.group(3)}")
                # Exception type
                exc_match = re.search(r"Caused by:\s+([\w\.]+)", line)
                if exc_match:
                    exception_type = exc_match.group(1)
                # Exception message
                msg_match = re.search(r":\s*(.+)$", line)
                if msg_match and exception_type:
                    exception_message = msg_match.group(1)

            elif language == "javascript":
                # at function (file:line) or function@file:line
                frame_match = re.search(r"at\s+([\w\.]+)\s+\([^:]+:(\d+)", line)
                if not frame_match:
                    frame_match = re.search(r"([\w\.]+)@([^:]+):(\d+)", line)
                if frame_match:
                    frames.append(f"{frame_match.group(1)}:{frame_match.group(2)}")

        if frames or exception_type:
            stack.frames = frames
            stack.exception_type = exception_type
            stack.exception_message = exception_message
            return stack

        return None

    def _extract_generic(self, log_lines: List[str]) -> Optional[ErrorStack]:
        """
        Extract stack trace using generic patterns.

        Args:
            log_lines: List of log lines

        Returns:
            ErrorStack if found, None otherwise
        """
        stack = ErrorStack()
        frames = []

        for line in log_lines:
            # Generic frame patterns
            for pattern in [
                r'at\s+([\w\.]+)\([^:]+:(\d+)\)',
                r'File "([^"]+)", line (\d+)',
                r'([\w\.]+):(\d+)',
            ]:
                match = re.search(pattern, line)
                if match:
                    if len(match.groups()) == 2:
                        frames.append(f"{match.group(1)}:{match.group(2)}")
                    break

        if frames:
            stack.frames = frames
            return stack

        return None

    def extract_from_context(
        self, context_before: List[str], context_after: List[str]
    ) -> Optional[ErrorStack]:
        """
        Extract stack trace from error context.

        Args:
            context_before: Lines before the error
            context_after: Lines after the error

        Returns:
            ErrorStack if found, None otherwise
        """
        # Combine context to search for stack
        all_lines = context_before + context_after
        return self.extract(all_lines)
