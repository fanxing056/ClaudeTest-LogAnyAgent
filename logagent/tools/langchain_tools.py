"""
LangChain tool wrappers for custom tools.

This module provides LangChain-compatible wrappers for custom tools.
"""

from typing import Optional

try:
    from langchain.tools import StructuredTool
    from langchain_core.pydantic_v1 import BaseModel, Field
    LANGCHAIN_AVAILABLE = True
except ImportError:
    LANGCHAIN_AVAILABLE = False
    StructuredTool = None
    BaseModel = None
    Field = None

from .code_reader import CodeReader
from .config_reader import ConfigReader


def create_langchain_tools(config: dict = None) -> list:
    """
    Create LangChain-compatible tools from custom tools.

    Args:
        config: Configuration dictionary

    Returns:
        List of LangChain StructuredTool objects
    """
    if not LANGCHAIN_AVAILABLE:
        raise ImportError("LangChain is not installed. Install with: pip install langchain")

    tools_config = config or {}
    code_reader = CodeReader(tools_config)
    config_reader_inst = ConfigReader(tools_config)

    tools = []

    if BaseModel is not None and Field is not None:
        # CodeReader tool
        class CodeReaderInput(BaseModel):
            """Input schema for code reader."""
            file_path: str = Field(description="Path to the source code file")
            start_line: Optional[int] = Field(None, description="Starting line number (1-indexed)")
            end_line: Optional[int] = Field(None, description="Ending line number (inclusive)")

        tools.append(StructuredTool.from_function(
            func=code_reader.run,
            name="code_reader",
            description=(
                "Reads source code files to understand error context. "
                "Provide the file path and optionally line range. "
                "Use this when you need to see the code where an error occurred."
            ),
            args_schema=CodeReaderInput,
        ))

        # ConfigReader tool
        class ConfigReaderInput(BaseModel):
            """Input schema for config reader."""
            config_name: str = Field(description="Name or path of the configuration file")

        tools.append(StructuredTool.from_function(
            func=config_reader_inst.run,
            name="config_reader",
            description=(
                "Reads configuration files (JSON, YAML, TOML, INI) to understand environment settings. "
                "Use this to check for configuration errors that might cause issues."
            ),
            args_schema=ConfigReaderInput,
        ))

        # Search code tool
        class SearchCodeInput(BaseModel):
            """Input schema for code search."""
            pattern: str = Field(description="Regular expression pattern to search for")
            file_extension: Optional[str] = Field(None, description="File extension filter (e.g., '.py')")
            max_results: Optional[int] = Field(50, description="Maximum number of results")

        tools.append(StructuredTool.from_function(
            func=lambda **kwargs: "\n".join(code_reader.search_code(**kwargs)),
            name="search_code",
            description=(
                "Searches for code patterns in source files using regular expressions. "
                "Use this to find where a function, class, or variable is defined/used."
            ),
            args_schema=SearchCodeInput,
        ))

        # List configs tool
        class ListConfigsInput(BaseModel):
            """Input schema for listing configs."""
            pass

        tools.append(StructuredTool.from_function(
            func=lambda **kwargs: "\n".join(config_reader_inst.list_configs()),
            name="list_configs",
            description="Lists all available configuration files in the configured directories.",
            args_schema=ListConfigsInput,
        ))

    return tools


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
        "1. code_reader - Read source code files",
        "   Usage: Provide file_path and optionally start_line/end_line",
        "",
        "2. config_reader - Read configuration files",
        "   Usage: Provide config_name (file name or path)",
        "",
        "3. search_code - Search for code patterns",
        "   Usage: Provide regex pattern, optionally file_extension and max_results",
        "",
        "4. list_configs - List available configuration files",
        "   Usage: No parameters required",
    ]

    return "\n".join(descriptions)
