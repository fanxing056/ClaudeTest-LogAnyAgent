"""
File utility functions.

This module provides common file operations.
"""

import os
from pathlib import Path
from typing import List, Optional


def ensure_dir(path: str) -> Path:
    """
    Ensure a directory exists, creating it if necessary.

    Args:
        path: Directory path

    Returns:
        Path object
    """
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return p


def get_file_size(file_path: str) -> int:
    """
    Get the size of a file in bytes.

    Args:
        file_path: Path to the file

    Returns:
        File size in bytes
    """
    return os.path.getsize(file_path)


def count_lines(file_path: str, encoding: str = "utf-8") -> int:
    """
    Count the number of lines in a file.

    Args:
        file_path: Path to the file
        encoding: File encoding

    Returns:
        Number of lines
    """
    with open(file_path, "r", encoding=encoding) as f:
        return sum(1 for _ in f)


def find_files(
    directory: str, pattern: str = "*.log", recursive: bool = True
) -> List[str]:
    """
    Find files matching a pattern.

    Args:
        directory: Directory to search
        pattern: Glob pattern to match
        recursive: Whether to search recursively

    Returns:
        List of matching file paths
    """
    path = Path(directory)
    if recursive:
        return [str(f) for f in path.rglob(pattern)]
    return [str(f) for f in path.glob(pattern)]


def read_file_lines(
    file_path: str, start_line: int = 0, end_line: Optional[int] = None, encoding: str = "utf-8"
) -> List[str]:
    """
    Read specific lines from a file.

    Args:
        file_path: Path to the file
        start_line: Starting line number (0-indexed)
        end_line: Ending line number (exclusive), None for end of file
        encoding: File encoding

    Returns:
        List of lines
    """
    with open(file_path, "r", encoding=encoding) as f:
        lines = f.readlines()

    if end_line is None:
        return lines[start_line:]
    return lines[start_line:end_line]


def get_file_extension(file_path: str) -> str:
    """
    Get the extension of a file.

    Args:
        file_path: Path to the file

    Returns:
        File extension (including the dot)
    """
    return Path(file_path).suffix


def is_text_file(file_path: str, sample_size: int = 1024) -> bool:
    """
    Check if a file is likely a text file.

    Args:
        file_path: Path to the file
        sample_size: Number of bytes to sample

    Returns:
        True if file appears to be text
    """
    try:
        with open(file_path, "rb") as f:
            sample = f.read(sample_size)

        # Check for null bytes (common in binary files)
        if b"\x00" in sample:
            return False

        # Try to decode as UTF-8
        try:
            sample.decode("utf-8")
            return True
        except UnicodeDecodeError:
            return False

    except (IOError, OSError):
        return False


def sanitize_filename(filename: str) -> str:
    """
    Sanitize a filename by removing/replacing problematic characters.

    Args:
        filename: Original filename

    Returns:
        Sanitized filename
    """
    # Replace problematic characters
    replacements = {
        "/": "_",
        "\\": "_",
        ":": "_",
        "*": "_",
        "?": "_",
        '"': "_",
        "<": "_",
        ">": "_",
        "|": "_",
        "\n": "",
        "\r": "",
        "\t": "",
    }

    for old, new in replacements.items():
        filename = filename.replace(old, new)

    # Remove leading/trailing spaces and dots
    filename = filename.strip(" .")

    return filename or "unnamed"


def resolve_path(path: str, base_dir: Optional[str] = None) -> str:
    """
    Resolve a path to an absolute path.

    Args:
        path: Path to resolve
        base_dir: Base directory for relative paths

    Returns:
        Resolved absolute path
    """
    p = Path(path)

    if p.is_absolute():
        return str(p.resolve())

    if base_dir:
        base = Path(base_dir)
        return str((base / p).resolve())

    return str(p.resolve())
