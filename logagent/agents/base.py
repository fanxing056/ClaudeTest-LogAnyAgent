"""
Base classes for AI agents.

This module defines the abstract base class for all agents.
"""

from abc import abstractmethod
from typing import Any, Dict

from ..core.base import BaseComponent


class BaseAgent(BaseComponent):
    """
    Abstract base class for AI agents.

    All agents must inherit from this class and implement
    the required methods.
    """

    @abstractmethod
    def analyze(self, data: Any) -> Dict[str, Any]:
        """
        Analyze the input data.

        Args:
            data: Input data to analyze

        Returns:
            Analysis results
        """
        pass

    @abstractmethod
    def chat(self, message: str, context: Dict[str, Any] = None) -> str:
        """
        Handle a chat message.

        Args:
            message: User message
            context: Optional context information

        Returns:
            Agent response
        """
        pass
