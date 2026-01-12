"""
Base classes for report generators.

This module defines the abstract base class for all reporters.
"""

from abc import abstractmethod

from ..core.base import BaseComponent
from ..models.analysis_result import AnalysisResult


class BaseReporter(BaseComponent):
    """
    Abstract base class for report generators.

    All reporters must inherit from this class and implement
    the required methods.
    """

    @abstractmethod
    def generate(self, result: AnalysisResult) -> str:
        """
        Generate a report from analysis results.

        Args:
            result: AnalysisResult to generate report from

        Returns:
            Report as a string
        """
        pass

    @abstractmethod
    def save(self, result: AnalysisResult, output_path: str) -> None:
        """
        Save a report to a file.

        Args:
            result: AnalysisResult to generate report from
            output_path: Path to save the report
        """
        pass
