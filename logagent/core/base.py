"""
Core base classes for LogAnyAgent.

This module defines the foundational interfaces and base classes
that all other components inherit from.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict


class BaseComponent(ABC):
    """
    Base component class that all system components inherit from.

    Provides common initialization and validation interface.
    """

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize the component with configuration.

        Args:
            config: Configuration dictionary for the component
        """
        self.config = config or {}
        self.validate()

    @abstractmethod
    def validate(self) -> bool:
        """
        Validate the component configuration.

        Returns:
            True if configuration is valid

        Raises:
            ValueError: If configuration is invalid
        """
        pass


class BaseCollector(BaseComponent):
    """
    Base class for data collectors.

    Collectors are responsible for gathering data from various sources.
    """

    @abstractmethod
    def collect(self, source: str) -> Any:
        """
        Collect data from the specified source.

        Args:
            source: The source to collect data from (file path, URL, etc.)

        Returns:
            Collected data

        Raises:
            CollectionError: If collection fails
        """
        pass


class BaseProcessor(BaseComponent):
    """
    Base class for data processors.

    Processors transform or manipulate data in some way.
    """

    @abstractmethod
    def process(self, data: Any) -> Any:
        """
        Process the input data.

        Args:
            data: Input data to process

        Returns:
            Processed data

        Raises:
            ProcessingError: If processing fails
        """
        pass


class BaseAnalyzer(BaseComponent):
    """
    Base class for analyzers.

    Analyzers examine data and extract insights or patterns.
    """

    @abstractmethod
    def analyze(self, data: Any) -> Dict[str, Any]:
        """
        Analyze the input data.

        Args:
            data: Input data to analyze

        Returns:
            Analysis results as a dictionary

        Raises:
            AnalysisError: If analysis fails
        """
        pass
