"""
Analysis result data models.

This module defines the data structures for analysis results.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, TYPE_CHECKING
from datetime import datetime

if TYPE_CHECKING:
    from .error_info import ErrorInfo


@dataclass
class AnalysisResult:
    """
    Represents the result of a log analysis.

    Attributes:
        task_id: Unique identifier for the analysis task
        log_file_path: Path to the analyzed log file
        total_lines: Total number of log lines analyzed
        error_count: Number of errors detected
        errors: List of detected errors
        summary: Summary of the analysis
        analysis_time: When the analysis was performed
        metadata: Additional metadata about the analysis
    """

    task_id: str
    log_file_path: str
    total_lines: int
    error_count: int
    errors: List["ErrorInfo"] = field(default_factory=list)
    summary: str = ""
    analysis_time: Optional[datetime] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """
        Convert the analysis result to a dictionary.

        Returns:
            Dictionary representation of the analysis result
        """
        return {
            "task_id": self.task_id,
            "log_file_path": self.log_file_path,
            "total_lines": self.total_lines,
            "error_count": self.error_count,
            "errors": [error.to_dict() for error in self.errors],
            "summary": self.summary,
            "analysis_time": self.analysis_time.isoformat() if self.analysis_time else None,
            "metadata": self.metadata,
        }

    def get_error_types_summary(self) -> Dict[str, int]:
        """
        Get a summary of error types and their counts.

        Returns:
            Dictionary mapping error types to their counts
        """
        error_types = {}
        for error in self.errors:
            error_types[error.error_type] = error_types.get(error.error_type, 0) + 1
        return error_types

    def get_unresolved_errors(self) -> List["ErrorInfo"]:
        """
        Get all unresolved errors.

        Returns:
            List of unresolved errors
        """
        return [error for error in self.errors if not error.resolved]

    def get_errors_by_module(self) -> Dict[str, List["ErrorInfo"]]:
        """
        Group errors by module.

        Returns:
            Dictionary mapping module names to lists of errors
        """
        module_errors = {}
        for error in self.errors:
            module = error.module or "Unknown"
            if module not in module_errors:
                module_errors[module] = []
            module_errors[module].append(error)
        return module_errors
