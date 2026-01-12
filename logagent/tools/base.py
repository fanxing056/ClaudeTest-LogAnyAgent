"""
Base classes for tools.

This module defines the abstract base class for all tools.
"""

from abc import ABC, abstractmethod
from typing import Any


class BaseTool(ABC):
    """
    Abstract base class for tools.

    All tools must inherit from this class and implement
    the required methods.
    """

    @abstractmethod
    def get_name(self) -> str:
        """
        Get the tool name.

        Returns:
            Tool name identifier
        """
        pass

    @abstractmethod
    def get_description(self) -> str:
        """
        Get the tool description.

        Returns:
            Description of what the tool does
        """
        pass

    @abstractmethod
    def run(self, **kwargs) -> Any:
        """
        Execute the tool.

        Args:
            **kwargs: Tool-specific arguments

        Returns:
            Tool execution result
        """
        pass
