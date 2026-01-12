"""
Task data models.

This module defines the data structures for analysis tasks.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, TYPE_CHECKING
from datetime import datetime
from enum import Enum

if TYPE_CHECKING:
    from .analysis_result import AnalysisResult


class TaskStatus(Enum):
    """
    Enumeration of task statuses.

    Represents the lifecycle of an analysis task.
    """

    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

    def is_terminal(self) -> bool:
        """Check if this status is a terminal state."""
        return self in [self.COMPLETED, self.FAILED, self.CANCELLED]


class TaskPriority(Enum):
    """
    Enumeration of task priorities.

    Used for task scheduling and execution order.
    """

    LOW = 1
    MEDIUM = 2
    HIGH = 3
    URGENT = 4


@dataclass
class Task:
    """
    Represents an analysis task.

    Attributes:
        task_id: Unique identifier for the task
        log_source: Path to the log file or source identifier
        status: Current status of the task
        priority: Task priority for scheduling
        created_at: When the task was created
        started_at: When the task started execution
        completed_at: When the task completed
        error_message: Error message if task failed
        result: Analysis result (available after completion)
        config: Additional task configuration
    """

    task_id: str
    log_source: str
    status: TaskStatus = TaskStatus.PENDING
    priority: TaskPriority = TaskPriority.MEDIUM
    created_at: datetime = field(default_factory=datetime.now)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None
    result: Optional["AnalysisResult"] = None
    config: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """
        Convert the task to a dictionary.

        Returns:
            Dictionary representation of the task
        """
        return {
            "task_id": self.task_id,
            "log_source": self.log_source,
            "status": self.status.value,
            "priority": self.priority.value,
            "created_at": self.created_at.isoformat(),
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "error_message": self.error_message,
            "config": self.config,
            "has_result": self.result is not None,
        }

    def get_duration(self) -> Optional[float]:
        """
        Get the task execution duration in seconds.

        Returns:
            Duration in seconds, or None if task hasn't completed
        """
        if self.started_at and self.completed_at:
            return (self.completed_at - self.started_at).total_seconds()
        return None

    def is_running(self) -> bool:
        """Check if the task is currently running."""
        return self.status == TaskStatus.RUNNING

    def is_completed(self) -> bool:
        """Check if the task completed successfully."""
        return self.status == TaskStatus.COMPLETED

    def is_failed(self) -> bool:
        """Check if the task failed."""
        return self.status == TaskStatus.FAILED
