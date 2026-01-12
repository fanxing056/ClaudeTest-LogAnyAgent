"""
Task queue for managing analysis tasks.

This module provides a priority-based task queue.
"""

import threading
import heapq
from typing import Optional, Dict, List
from collections import OrderedDict

from ..models.task import Task, TaskStatus


class TaskQueue:
    """
    Priority-based task queue for analysis tasks.

    Tasks are ordered by priority (higher priority first).
    Thread-safe for concurrent access.
    """

    def __init__(self, max_size: int = 1000):
        """
        Initialize the task queue.

        Args:
            max_size: Maximum number of tasks in the queue
        """
        self._queue = []
        self._tasks: Dict[str, Task] = {}
        self._lock = threading.Lock()
        self._condition = threading.Condition(self._lock)
        self._counter = 0  # For FIFO ordering within same priority
        self.max_size = max_size

    def put(self, task: Task) -> None:
        """
        Add a task to the queue.

        Args:
            task: Task to add
        """
        with self._lock:
            if len(self._tasks) >= self.max_size:
                raise ValueError(f"Task queue is full (max_size={self.max_size})")

            self._tasks[task.task_id] = task

            # Use negative priority for max-heap behavior (PriorityQueue is min-heap)
            # Also include counter for FIFO ordering within same priority
            heapq.heappush(self._queue, (-task.priority.value, self._counter, task))
            self._counter += 1
            self._condition.notify()

    def get(self) -> Optional[Task]:
        """
        Get the next task from the queue.

        Returns:
            Task object or None if queue is empty
        """
        with self._lock:
            while not self._queue:
                return None

            _, _, task = heapq.heappop(self._queue)
            return task

    def get_task(self, task_id: str) -> Optional[Task]:
        """
        Get a task by ID.

        Args:
            task_id: Task ID

        Returns:
            Task object or None if not found
        """
        with self._lock:
            return self._tasks.get(task_id)

    def update_status(self, task_id: str, status: TaskStatus) -> None:
        """
        Update the status of a task.

        Args:
            task_id: Task ID
            status: New status
        """
        with self._lock:
            task = self._tasks.get(task_id)
            if task:
                task.status = status

    def remove(self, task_id: str) -> bool:
        """
        Remove a task from the queue.

        Args:
            task_id: Task ID to remove

        Returns:
            True if task was removed, False if not found
        """
        with self._lock:
            if task_id in self._tasks:
                del self._tasks[task_id]
                # Rebuild heap without the removed task
                self._queue = [item for item in self._queue if item[2].task_id != task_id]
                heapq.heapify(self._queue)
                return True
            return False

    def get_all_tasks(self) -> List[Task]:
        """
        Get all tasks in the queue.

        Returns:
            List of all tasks
        """
        with self._lock:
            return list(self._tasks.values())

    def get_tasks_by_status(self, status: TaskStatus) -> List[Task]:
        """
        Get tasks filtered by status.

        Args:
            status: Task status to filter by

        Returns:
            List of tasks with the specified status
        """
        with self._lock:
            return [task for task in self._tasks.values() if task.status == status]

    def size(self) -> int:
        """
        Get the number of tasks in the queue.

        Returns:
            Number of tasks
        """
        with self._lock:
            return len(self._tasks)

    def empty(self) -> bool:
        """
        Check if the queue is empty.

        Returns:
            True if queue is empty
        """
        with self._lock:
            return len(self._tasks) == 0

    def clear(self) -> None:
        """Clear all tasks from the queue."""
        with self._lock:
            self._queue.clear()
            self._tasks.clear()
