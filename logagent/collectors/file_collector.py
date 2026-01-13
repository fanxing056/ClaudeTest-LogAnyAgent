"""
File-based log collector.

This module provides functionality to collect logs from local files.
"""

from typing import List
from pathlib import Path

from ..core.exceptions import CollectionError
from ..models.log_entry import LogEntry
from .base import BaseLogCollector
from .parser import LogParser


class FileCollector(BaseLogCollector):
    """
    Collector for local log files.

    Supports collecting logs from:
    - Single files
    - Directories (all .log files)
    - Multiple file paths
    """

    def __init__(self, config: dict):
        """
        Initialize the file collector.

        Args:
            config: Configuration dictionary with keys:
                - encoding: File encoding (default: utf-8)
                - max_lines: Maximum lines to read per file
                - follow_symlinks: Whether to follow symbolic links
        """
        # Initialize attributes before calling super().__init__() to avoid issues with validate()
        self.encoding = config.get("encoding", "utf-8")
        self.max_lines = config.get("max_lines", 1_000_000)
        self.follow_symlinks = config.get("follow_symlinks", False)
        self.parser = None  # Will be set after super().__init__()
        super().__init__(config)
        self.parser = LogParser(self.encoding)

    def validate(self) -> bool:
        """Validate the collector configuration."""
        if self.max_lines <= 0:
            raise ValueError("max_lines must be positive")
        return True

    def collect(self, source: str) -> List[LogEntry]:
        """
        Collect logs from a file or directory.

        Args:
            source: Path to a log file or directory

        Returns:
            List of LogEntry objects

        Raises:
            CollectionError: If collection fails
        """
        path = Path(source)

        if not path.exists():
            raise CollectionError(f"Path does not exist: {source}")

        if path.is_file():
            return self._collect_file(path)

        if path.is_dir():
            return self._collect_directory(path)

        raise CollectionError(f"Unsupported path type: {source}")

    def collect_batch(self, sources: List[str]) -> dict:
        """
        Collect logs from multiple sources.

        Args:
            sources: List of file or directory paths

        Returns:
            Dictionary mapping source paths to LogEntry lists
        """
        results = {}
        for source in sources:
            try:
                results[source] = self.collect(source)
            except CollectionError as e:
                results[source] = {"error": str(e)}
        return results

    def _collect_file(self, file_path: Path) -> List[LogEntry]:
        """
        Collect logs from a single file.

        Args:
            file_path: Path to the log file

        Returns:
            List of LogEntry objects

        Raises:
            CollectionError: If file cannot be read
        """
        if not file_path.is_file():
            raise CollectionError(f"Not a file: {file_path}")

        if not self.follow_symlinks and file_path.is_symlink():
            raise CollectionError(f"Symbolic link (follow_symlinks=False): {file_path}")

        log_entries = []

        try:
            with open(file_path, "r", encoding=self.encoding) as f:
                for line_num, line in enumerate(f, 1):
                    if line_num > self.max_lines:
                        break

                    if line.strip():  # Skip empty lines
                        try:
                            entry = self.parser.parse_line(line, line_num)
                            log_entries.append(entry)
                        except Exception as e:
                            # Continue parsing even if one line fails
                            log_entries.append(
                                LogEntry(
                                    line_number=line_num,
                                    raw=line.rstrip("\n\r"),
                                    message=f"[Parse Error: {e}]",
                                )
                            )

        except UnicodeDecodeError as e:
            raise CollectionError(f"Encoding error in file {file_path}: {e}")

        except IOError as e:
            raise CollectionError(f"Failed to read file {file_path}: {e}")

        return log_entries

    def _collect_directory(self, dir_path: Path) -> List[LogEntry]:
        """
        Collect logs from all .log files in a directory.

        Args:
            dir_path: Path to the directory

        Returns:
            List of LogEntry objects from all files
        """
        log_entries = []

        # Find all .log files
        log_files = list(dir_path.glob("*.log"))

        if not log_files:
            # Also try without extension (files that look like logs)
            for item in dir_path.iterdir():
                if item.is_file() and not item.name.startswith("."):
                    log_files.append(item)

        for file_path in sorted(log_files):
            try:
                entries = self._collect_file(file_path)
                log_entries.extend(entries)
            except CollectionError as e:
                # Continue with other files even if one fails
                log_entries.append(
                    LogEntry(
                        line_number=0,
                        raw=f"[Collection Error in {file_path}: {e}]",
                        message=f"Failed to collect {file_path}",
                    )
                )

        return log_entries
