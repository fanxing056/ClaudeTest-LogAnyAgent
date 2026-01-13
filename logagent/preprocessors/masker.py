"""
Sensitive information masker for log entries.

This module provides functionality to mask sensitive information in logs.
"""

import re
from typing import List

from ..core.exceptions import ProcessingError
from ..models.log_entry import LogEntry
from .base import BasePreprocessor


class SensitiveInfoMasker(BasePreprocessor):
    """
    Masks sensitive information in log entries.

    Supports masking:
    - Email addresses
    - IP addresses
    - Phone numbers
    - Passwords and API keys
    - Credit card numbers
    - Custom patterns
    """

    # Predefined patterns for sensitive information
    PATTERNS = {
        "email": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",
        "ip": r"\b(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\b",
        "phone": r"\b1[3-9]\d{9}\b",
        "password": r"(password|passwd|pwd)[\s:=]+[^\s]+",
        "token": r"(token|api_key|secret|access_token|auth_token)[\s:=]+[^\s]+",
        "credit_card": r"\b(?:\d[ -]*?){13,16}\b",
        "ssn": r"\b\d{3}-\d{2}-\d{4}\b",
    }

    def __init__(self, config: dict = None):
        """
        Initialize the masker.

        Args:
            config: Configuration dictionary with keys:
                - mask_char: Character to use for masking (default: *)
                - patterns: List of pattern names to enable (default: all)
                - custom_patterns: Dict of custom pattern name -> regex
        """
        # Initialize attributes before calling super().__init__() to avoid issues with validate()
        config = config or {}
        self.mask_char = config.get("mask_char", "*")
        enabled = config.get("patterns", list(self.PATTERNS.keys()))
        self.enabled_patterns = {p: self.PATTERNS[p] for p in enabled if p in self.PATTERNS}
        self.enabled_patterns.update(config.get("custom_patterns", {}))
        super().__init__(config)

    def validate(self) -> bool:
        """Validate the masker configuration."""
        if len(self.mask_char) != 1:
            raise ValueError("mask_char must be a single character")
        return True

    def process(self, log_entries: List[LogEntry]) -> List[LogEntry]:
        """
        Mask sensitive information in log entries.

        Args:
            log_entries: List of LogEntry objects to process

        Returns:
            List of LogEntry objects with masked information
        """
        masked_entries = []

        for entry in log_entries:
            try:
                masked_entry = self._mask_entry(entry)
                masked_entries.append(masked_entry)
            except Exception as e:
                raise ProcessingError(f"Failed to mask entry at line {entry.line_number}: {e}")

        return masked_entries

    def _mask_entry(self, entry: LogEntry) -> LogEntry:
        """
        Mask sensitive information in a single log entry.

        Args:
            entry: LogEntry to mask

        Returns:
            LogEntry with masked information
        """
        # Create a copy to avoid modifying original
        masked_message = entry.message
        masked_raw = entry.raw

        # Apply each pattern
        for pattern_name, pattern in self.enabled_patterns.items():
            try:
                masked_message = re.sub(pattern, self._replace, masked_message, flags=re.IGNORECASE)
                masked_raw = re.sub(pattern, self._replace, masked_raw, flags=re.IGNORECASE)
            except re.error as e:
                # Skip invalid patterns
                continue

        entry.message = masked_message
        entry.raw = masked_raw.rstrip("\r\n")

        return entry

    def _replace(self, match: re.Match) -> str:
        """
        Replace a matched string with mask characters.

        Args:
            match: Regex match object

        Returns:
            Masked string
        """
        return self.mask_char * len(match.group())

    def add_custom_pattern(self, name: str, pattern: str) -> None:
        """
        Add a custom masking pattern.

        Args:
            name: Name for the pattern
            pattern: Regex pattern to match
        """
        try:
            re.compile(pattern)
            self.enabled_patterns[name] = pattern
        except re.error as e:
            raise ValueError(f"Invalid regex pattern: {e}")
