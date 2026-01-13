"""
LangChain tool wrappers for custom tools.

This module provides LangChain 1.2.3 compatible tools using the @tool decorator.
"""

from typing import Optional
from dataclasses import dataclass

try:
    from langchain.tools import tool
    LANGCHAIN_AVAILABLE = True
except ImportError:
    LANGCHAIN_AVAILABLE = False

# Try to import ToolRuntime for context-aware tools
try:
    from langchain.tools import ToolRuntime
    TOOL_RUNTIME_AVAILABLE = True
except ImportError:
    ToolRuntime = None
    TOOL_RUNTIME_AVAILABLE = False


# Context schema for tools
@dataclass
class AnalysisContext:
    """Runtime context for analysis tools."""

    source_roots: list
    config_dirs: list


# Global context holder
_context_holder = {"context": None}


def set_analysis_context(context: AnalysisContext) -> None:
    """Set the global analysis context."""
    _context_holder["context"] = context


def get_analysis_context() -> Optional[AnalysisContext]:
    """Get the global analysis context."""
    return _context_holder["context"]


def create_langchain_tools(config: dict = None) -> list:
    """
    Create LangChain-compatible tools using @tool decorator.

    Args:
        config: Configuration dictionary with source_roots and config_dirs

    Returns:
        List of tool functions decorated with @tool
    """
    if not LANGCHAIN_AVAILABLE:
        raise ImportError("LangChain 1.2.3 not installed. Install with: pip install 'langchain==1.2.3'")

    tools_config = config or {}

    # Set up context
    context = AnalysisContext(
        source_roots=tools_config.get("source_roots", []),
        config_dirs=tools_config.get("config_dirs", ["./config"]),
    )
    set_analysis_context(context)

    # Import tool decorator
    from langchain.tools import tool as langchain_tool

    # Define tools using @tool decorator
    @langchain_tool
    def read_code_file(file_path: str, start_line: Optional[int] = None, end_line: Optional[int] = None) -> str:
        """
        Read source code files to understand error context.

        Args:
            file_path: Path to the source code file
            start_line: Optional starting line number (1-indexed)
            end_line: Optional ending line number (inclusive)

        Returns:
            File content or specified line range
        """
        from .code_reader import CodeReader

        ctx = get_analysis_context()
        reader_config = {
            "source_roots": ctx.source_roots if ctx else [],
            "max_file_size": 1_000_000,
            "encoding": "utf-8",
        }
        reader = CodeReader(reader_config)
        return reader.run(file_path, start_line=start_line, end_line=end_line)

    @langchain_tool
    def search_code(pattern: str, file_extension: Optional[str] = None, max_results: int = 50) -> str:
        """
        Search for code patterns in source files using regular expressions.

        Args:
            pattern: Regular expression pattern to search for
            file_extension: Optional file extension filter (e.g., '.py')
            max_results: Maximum number of results to return

        Returns:
            Search results with file locations and matching lines
        """
        from .code_reader import CodeReader

        ctx = get_analysis_context()
        reader_config = {
            "source_roots": ctx.source_roots if ctx else [],
            "max_file_size": 1_000_000,
            "encoding": "utf-8",
        }
        reader = CodeReader(reader_config)
        results = reader.search_code(pattern, file_extension, max_results)
        return "\n".join(results) if results else "No matches found"

    @langchain_tool
    def read_config_file(config_name: str) -> str:
        """
        Read configuration files (JSON, YAML, TOML, INI) to understand environment settings.

        Args:
            config_name: Name or path of the configuration file

        Returns:
            Configuration data as a string representation
        """
        from .config_reader import ConfigReader

        ctx = get_analysis_context()
        reader_config = {
            "config_dirs": ctx.config_dirs if ctx else ["./config"],
            "encoding": "utf-8",
        }
        reader = ConfigReader(reader_config)
        result = reader.run(config_name)

        # Convert dict result to string
        if isinstance(result, dict):
            if "error" in result:
                return f"Error: {result['error']}"
            if "raw_content" in result:
                return f"Config file: {result.get('file', config_name)}\n\n{result['raw_content']}"
            return str(result)
        return result

    @langchain_tool
    def list_config_files() -> str:
        """
        List all available configuration files in the configured directories.

        Returns:
            List of configuration file paths
        """
        from .config_reader import ConfigReader

        ctx = get_analysis_context()
        reader_config = {
            "config_dirs": ctx.config_dirs if ctx else ["./config"],
            "encoding": "utf-8",
        }
        reader = ConfigReader(reader_config)
        configs = reader.list_configs()
        return "\n".join(configs) if configs else "No configuration files found"

    @langchain_tool
    def read_function_from_code(file_path: str, function_name: str, language: str = "python") -> str:
        """
        Read a specific function from a source code file.

        Args:
            file_path: Path to the source file
            function_name: Name of the function to read
            language: Programming language (default: python)

        Returns:
            Function code
        """
        from .code_reader import CodeReader

        ctx = get_analysis_context()
        reader_config = {
            "source_roots": ctx.source_roots if ctx else [],
            "max_file_size": 1_000_000,
            "encoding": "utf-8",
        }
        reader = CodeReader(reader_config)
        return reader.read_function(file_path, function_name, language)

    return [
        read_code_file,
        search_code,
        read_config_file,
        list_config_files,
        read_function_from_code,
    ]


def get_tool_descriptions(config: dict = None) -> str:
    """
    Get descriptions of all available tools.

    Args:
        config: Configuration dictionary

    Returns:
        Formatted string describing available tools
    """
    descriptions = [
        "Available Tools:",
        "",
        "1. read_code_file - Read source code files",
        "   Args: file_path (required), start_line (optional), end_line (optional)",
        "",
        "2. search_code - Search for code patterns",
        "   Args: pattern (required), file_extension (optional), max_results (optional)",
        "",
        "3. read_config_file - Read configuration files",
        "   Args: config_name (required)",
        "",
        "4. list_config_files - List available configuration files",
        "   Args: None",
        "",
        "5. read_function_from_code - Read a specific function from code",
        "   Args: file_path (required), function_name (required), language (optional)",
    ]

    return "\n".join(descriptions)
