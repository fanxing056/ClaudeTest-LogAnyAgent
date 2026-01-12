"""
Error information data models.

This module defines the data structures for representing detected errors.
"""

from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime


@dataclass
class ErrorStack:
    """
    Represents an error stack trace.

    Attributes:
        frames: List of stack frame information
        exception_type: Type of the exception
        exception_message: Exception message
    """

    frames: List[str] = field(default_factory=list)
    exception_type: Optional[str] = None
    exception_message: Optional[str] = None

    def to_dict(self) -> dict:
        """Convert to dictionary representation."""
        return {
            "frames": self.frames,
            "exception_type": self.exception_type,
            "exception_message": self.exception_message,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "ErrorStack":
        """Create ErrorStack from dictionary."""
        return cls(
            frames=data.get("frames", []),
            exception_type=data.get("exception_type"),
            exception_message=data.get("exception_message"),
        )


@dataclass
class ErrorInfo:
    """
    Represents a detected error in the logs.

    Attributes:
        error_id: Unique identifier for this error
        log_entry_index: Index of the log entry where error occurred
        error_type: Type/classification of the error
        error_message: The error message
        stack_trace: Stack trace information (if available)
        context_before: Log lines before the error
        context_after: Log lines after the error
        occurrence_time: When the error occurred
        module: Module where error occurred
        resolved: Whether the error has been resolved
        root_cause: Analysis of the root cause
        solution: Suggested solution
    """

    error_id: str
    log_entry_index: int
    error_type: str
    error_message: str
    stack_trace: Optional[ErrorStack] = None
    context_before: List[str] = field(default_factory=list)
    context_after: List[str] = field(default_factory=list)
    occurrence_time: Optional[datetime] = None
    module: Optional[str] = None
    resolved: bool = False
    root_cause: Optional[str] = None
    solution: Optional[str] = None

    def to_dict(self) -> dict:
        """Convert to dictionary representation."""
        return {
            "error_id": self.error_id,
            "log_entry_index": self.log_entry_index,
            "error_type": self.error_type,
            "error_message": self.error_message,
            "stack_trace": self.stack_trace.to_dict() if self.stack_trace else None,
            "context_before": self.context_before,
            "context_after": self.context_after,
            "occurrence_time": self.occurrence_time.isoformat() if self.occurrence_time else None,
            "module": self.module,
            "resolved": self.resolved,
            "root_cause": self.root_cause,
            "solution": self.solution,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "ErrorInfo":
        """Create ErrorInfo from dictionary."""
        occurrence_time = data.get("occurrence_time")
        if occurrence_time and isinstance(occurrence_time, str):
            occurrence_time = datetime.fromisoformat(occurrence_time)

        stack_trace = data.get("stack_trace")
        if stack_trace and isinstance(stack_trace, dict):
            stack_trace = ErrorStack.from_dict(stack_trace)

        return cls(
            error_id=data["error_id"],
            log_entry_index=data["log_entry_index"],
            error_type=data["error_type"],
            error_message=data["error_message"],
            stack_trace=stack_trace,
            context_before=data.get("context_before", []),
            context_after=data.get("context_after", []),
            occurrence_time=occurrence_time,
            module=data.get("module"),
            resolved=data.get("resolved", False),
            root_cause=data.get("root_cause"),
            solution=data.get("solution"),
        )

    def get_context_summary(self, lines: int = 3) -> str:
        """
        Get a summary of the error context.

        Args:
            lines: Number of lines to include before and after

        Returns:
            Formatted context string
        """
        parts = []

        if self.context_before:
            parts.append("Before:")
            parts.extend(self.context_before[-lines:])

        parts.append(f"ERROR: {self.error_message}")

        if self.context_after:
            parts.extend(self.context_after[:lines])

        return "\n".join(parts)
