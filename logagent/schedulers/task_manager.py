"""
Task manager for managing analysis tasks.

This module provides functionality to create and manage analysis tasks.
"""

import uuid
from typing import List, Dict, Any, Optional
from datetime import datetime
from pathlib import Path

from ..models.task import Task, TaskStatus, TaskPriority
from ..core.exceptions import TaskError
from .task_queue import TaskQueue


class TaskManager:
    """
    Manages analysis tasks throughout their lifecycle.

    Provides:
    - Task creation
    - Task retrieval
    - Task listing and filtering
    - Task cancellation
    """

    def __init__(self, config: dict = None):
        """
        Initialize the task manager.

        Args:
            config: Configuration dictionary
        """
        self.config = config or {}
        self.task_queue = TaskQueue(
            max_size=config.get("max_queue_size", 1000) if config else 1000
        )

    def create_task(
        self,
        log_source: str,
        priority: TaskPriority = TaskPriority.MEDIUM,
        config: Dict[str, Any] = None,
    ) -> Task:
        """
        Create a new analysis task.

        Args:
            log_source: Path to the log file or source
            priority: Task priority
            config: Additional task configuration

        Returns:
            Created Task object
        """
        task = Task(
            task_id=str(uuid.uuid4()),
            log_source=log_source,
            priority=priority,
            config=config or {},
        )
        self.task_queue.put(task)
        return task

    def get_task(self, task_id: str) -> Optional[Task]:
        """
        Get a task by ID.

        Args:
            task_id: Task ID

        Returns:
            Task object or None if not found
        """
        return self.task_queue.get_task(task_id)

    def list_tasks(
        self, status: Optional[TaskStatus] = None, limit: int = 100
    ) -> List[Task]:
        """
        List tasks with optional filtering.

        Args:
            status: Optional status filter
            limit: Maximum number of tasks to return

        Returns:
            List of tasks
        """
        if status:
            tasks = self.task_queue.get_tasks_by_status(status)
        else:
            tasks = self.task_queue.get_all_tasks()

        # Sort by created time (newest first)
        tasks = sorted(tasks, key=lambda t: t.created_at, reverse=True)
        return tasks[:limit]

    def cancel_task(self, task_id: str) -> bool:
        """
        Cancel a task.

        Args:
            task_id: Task ID to cancel

        Returns:
            True if task was cancelled, False otherwise
        """
        task = self.task_queue.get_task(task_id)
        if not task:
            return False

        if task.status in [TaskStatus.PENDING, TaskStatus.RUNNING]:
            task.status = TaskStatus.CANCELLED
            task.completed_at = datetime.now()
            return True

        return False

    def delete_task(self, task_id: str) -> bool:
        """
        Delete a task from the manager.

        Args:
            task_id: Task ID to delete

        Returns:
            True if task was deleted, False otherwise
        """
        return self.task_queue.remove(task_id)

    def update_task_status(self, task_id: str, status: TaskStatus) -> None:
        """
        Update the status of a task.

        Args:
            task_id: Task ID
            status: New status
        """
        self.task_queue.update_status(task_id, status)

    def get_task_count(self) -> Dict[str, int]:
        """
        Get task counts by status.

        Returns:
            Dictionary with counts for each status
        """
        tasks = self.task_queue.get_all_tasks()
        counts = {status.value: 0 for status in TaskStatus}

        for task in tasks:
            counts[task.status.value] += 1

        return counts

    def get_pending_tasks(self) -> List[Task]:
        """
        Get all pending tasks.

        Returns:
            List of pending tasks
        """
        return self.task_queue.get_tasks_by_status(TaskStatus.PENDING)

    def get_running_tasks(self) -> List[Task]:
        """
        Get all running tasks.

        Returns:
            List of running tasks
        """
        return self.task_queue.get_tasks_by_status(TaskStatus.RUNNING)

    def clear_completed_tasks(self, older_than_hours: int = 24) -> int:
        """
        Clear completed tasks older than specified hours.

        Args:
            older_than_hours: Age threshold in hours

        Returns:
            Number of tasks cleared
        """
        threshold = datetime.now().timestamp() - (older_than_hours * 3600)
        tasks = self.task_queue.get_all_tasks()
        cleared = 0

        for task in tasks:
            if task.status.is_terminal():
                if task.completed_at and task.completed_at.timestamp() < threshold:
                    if self.task_queue.remove(task.task_id):
                        cleared += 1

        return cleared
