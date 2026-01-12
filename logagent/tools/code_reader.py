"""
Code reader tool for reading source code.

This module provides functionality to read source code files
for error analysis.
"""

import re
from typing import Optional, List
from pathlib import Path

from .base import BaseTool


class CodeReader(BaseTool):
    """
    Tool for reading source code files.

    Supports:
    - Reading individual files
    - Reading specific line ranges
    - Searching for code patterns
    """

    def __init__(self, config: dict = None):
        """
        Initialize the code reader.

        Args:
            config: Configuration dictionary with keys:
                - source_roots: List of root directories for source code
                - max_file_size: Maximum file size to read (bytes)
                - encoding: File encoding (default: utf-8)
        """
        self.source_roots = config.get("source_roots", []) if config else []
        self.max_file_size = config.get("max_file_size", 1_000_000) if config else 1_000_000
        self.encoding = config.get("encoding", "utf-8") if config else "utf-8"

    def get_name(self) -> str:
        """Get the tool name."""
        return "code_reader"

    def get_description(self) -> str:
        """Get the tool description."""
        return "Reads source code files to understand error context. Can read specific files, line ranges, or search for patterns."

    def run(
        self,
        file_path: str,
        start_line: Optional[int] = None,
        end_line: Optional[int] = None,
    ) -> str:
        """
        Read a source code file.

        Args:
            file_path: Path to the source file
            start_line: Optional start line number (1-indexed)
            end_line: Optional end line number (inclusive)

        Returns:
            File content or specified line range
        """
        # Try to find file in source roots
        full_path = self._find_file(file_path)
        if not full_path:
            return f"File not found: {file_path}"

        return self._read_file(full_path, start_line, end_line)

    def _find_file(self, file_path: str) -> Optional[Path]:
        """
        Find a file in the source roots.

        Args:
            file_path: Relative or absolute file path

        Returns:
            Full Path object if found, None otherwise
        """
        # Try as absolute path first
        path = Path(file_path)
        if path.exists() and path.is_file():
            return path

        # Try relative to each source root
        for root in self.source_roots:
            root_path = Path(root)
            full_path = root_path / file_path
            if full_path.exists() and full_path.is_file():
                return full_path

        return None

    def _read_file(
        self, file_path: Path, start_line: Optional[int] = None, end_line: Optional[int] = None
    ) -> str:
        """
        Read content from a file.

        Args:
            file_path: Path to the file
            start_line: Optional start line number
            end_line: Optional end line number

        Returns:
            File content
        """
        # Check file size
        if file_path.stat().st_size > self.max_file_size:
            return f"File too large ({file_path.stat().st_size} bytes)"

        try:
            with open(file_path, "r", encoding=self.encoding) as f:
                lines = f.readlines()

            if start_line is not None or end_line is not None:
                start = max(1, start_line) if start_line else 1
                end = min(len(lines), end_line) if end_line else len(lines)
                lines = lines[start - 1:end]
                header = f"Lines {start}-{end} of {file_path}:\n"
                return header + "".join(lines)

            return f"File: {file_path}\n" + "".join(lines)

        except IOError as e:
            return f"Error reading file: {e}"
        except UnicodeDecodeError:
            return f"Encoding error: could not decode file with {self.encoding} encoding"

    def search_code(
        self, pattern: str, file_extension: Optional[str] = None, max_results: int = 50
    ) -> List[str]:
        """
        Search for code patterns in source files.

        Args:
            pattern: Regular expression pattern to search for
            file_extension: Optional file extension filter (e.g., ".py")
            max_results: Maximum number of results to return

        Returns:
            List of matching lines with file locations
        """
        results = []
        compiled_pattern = re.compile(pattern)

        for root in self.source_roots:
            root_path = Path(root)
            if not root_path.exists():
                continue

            for file_path in root_path.rglob("*"):
                if not file_path.is_file():
                    continue

                if file_extension and file_path.suffix != file_extension:
                    continue

                try:
                    with open(file_path, "r", encoding=self.encoding) as f:
                        for line_num, line in enumerate(f, 1):
                            if compiled_pattern.search(line):
                                results.append(f"{file_path}:{line_num}:{line.strip()}")
                                if len(results) >= max_results:
                                    return results
                except (IOError, UnicodeDecodeError):
                    continue

        return results

    def read_function(
        self, file_path: str, function_name: str, language: str = "python"
    ) -> str:
        """
        Read a specific function from a file.

        Args:
            file_path: Path to the source file
            function_name: Name of the function to read
            language: Programming language

        Returns:
            Function code
        """
        full_path = self._find_file(file_path)
        if not full_path:
            return f"File not found: {file_path}"

        try:
            with open(full_path, "r", encoding=self.encoding) as f:
                lines = f.readlines()

            if language == "python":
                return self._read_python_function(lines, function_name)
            else:
                return f"Language '{language}' not supported for function reading"

        except IOError as e:
            return f"Error reading file: {e}"

    def _read_python_function(self, lines: List[str], function_name: str) -> str:
        """Read a Python function from lines."""
        function_pattern = re.compile(rf"def\s+{function_name}\s*\(")
        indent_pattern = re.compile(r"^(\s*)")

        for i, line in enumerate(lines):
            if function_pattern.search(line):
                # Found the function
                base_indent = len(indent_pattern.match(line).group(1))
                function_lines = [line]

                # Read until we hit a line with less or equal indentation
                for j in range(i + 1, len(lines)):
                    next_line = lines[j]
                    if next_line.strip() == "":
                        function_lines.append(next_line)
                        continue

                    next_indent = len(indent_pattern.match(next_line).group(1))
                    if next_indent <= base_indent:
                        break
                    function_lines.append(next_line)

                return f"Function '{function_name}':\n" + "".join(function_lines)

        return f"Function '{function_name}' not found in file"
