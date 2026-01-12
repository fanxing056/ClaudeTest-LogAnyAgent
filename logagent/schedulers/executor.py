"""
Task executor for running analysis tasks.

This module provides functionality to execute analysis tasks.
"""

import threading
import time
from typing import Optional
from datetime import datetime
from pathlib import Path

from ..models.task import Task, TaskStatus
from ..config.settings import Settings
from ..core.exceptions import TaskError, AnalysisError
from .task_queue import TaskQueue
from .task_manager import TaskManager


class TaskExecutor:
    """
    Executes analysis tasks from the task queue.

    Runs tasks in separate thread(s) with proper lifecycle management.
    """

    def __init__(self, task_manager: TaskManager, settings: Settings):
        """
        Initialize the task executor.

        Args:
            task_manager: TaskManager instance
            settings: Application settings
        """
        self.task_manager = task_manager
        self.settings = settings
        self.running = False
        self.worker_thread: Optional[threading.Thread] = None
        self.current_task: Optional[Task] = None

    def start(self) -> None:
        """Start the executor thread."""
        if self.running:
            return

        self.running = True
        self.worker_thread = threading.Thread(target=self._run_loop, daemon=True)
        self.worker_thread.start()

    def stop(self) -> None:
        """Stop the executor thread."""
        self.running = False
        if self.worker_thread:
            self.worker_thread.join(timeout=5)
            self.worker_thread = None

    def _run_loop(self) -> None:
        """Main execution loop."""
        while self.running:
            try:
                # Get next task
                task = self.task_manager.task_queue.get()

                if task is None:
                    time.sleep(0.5)
                    continue

                if task.status != TaskStatus.PENDING:
                    continue

                # Execute the task
                self._execute_task(task)

            except Exception as e:
                # Log and continue
                print(f"Executor error: {e}")
                time.sleep(1)

    def _execute_task(self, task: Task) -> None:
        """
        Execute a single task.

        Args:
            task: Task to execute
        """
        self.current_task = task

        try:
            # Update status
            self.task_manager.update_task_status(task.task_id, TaskStatus.RUNNING)
            task.started_at = datetime.now()

            # Ensure directories exist
            self.settings.ensure_directories()

            # Import required modules
            from ..collectors.file_collector import FileCollector
            from ..preprocessors.normalizer import LogNormalizer
            from ..preprocessors.masker import SensitiveInfoMasker
            from ..detectors.error_detector import ErrorDetector
            from ..agents.log_analyzer import LogAnalyzer
            from ..reporters.markdown_reporter import MarkdownReporter

            # Step 1: Collect logs
            collector_config = {
                "encoding": "utf-8",
                "max_lines": self.settings.log_analysis.max_log_lines,
            }
            collector = FileCollector(collector_config)
            log_entries = collector.collect(task.log_source)

            # Step 2: Preprocess
            normalizer = LogNormalizer({})
            log_entries = normalizer.process(log_entries)

            if self.settings.log_analysis.enable_masking:
                masker = SensitiveInfoMasker(
                    {
                        "patterns": self.settings.log_analysis.mask_patterns,
                        "mask_char": "*",
                    }
                )
                log_entries = masker.process(log_entries)

            # Step 3: Detect errors
            detector_config = {
                "error_keywords": self.settings.log_analysis.error_keywords,
                "context_lines": self.settings.log_analysis.context_lines,
            }
            detector = ErrorDetector(detector_config)
            error_infos, _ = detector.analyze(log_entries)

            # Step 4: AI analysis
            analyzer = LogAnalyzer(self.settings)
            result = analyzer.analyze(log_entries, error_infos)
            result.log_file_path = task.log_source

            # Step 5: Generate report
            reporter = MarkdownReporter()
            output_path = Path(self.settings.output_dir) / f"{task.task_id}.md"
            reporter.save(result, str(output_path))

            # Update task with result
            task.result = result
            task.status = TaskStatus.COMPLETED
            task.completed_at = datetime.now()

        except Exception as e:
            task.status = TaskStatus.FAILED
            task.error_message = str(e)
            task.completed_at = datetime.now()

        finally:
            self.task_manager.update_task_status(task.task_id, task.status)
            self.current_task = None

    def execute_task_sync(self, task: Task) -> None:
        """
        Execute a task synchronously.

        Args:
            task: Task to execute
        """
        self._execute_task(task)

    def get_current_task(self) -> Optional[Task]:
        """
        Get the currently executing task.

        Returns:
            Current task or None
        """
        return self.current_task

    def is_running(self) -> bool:
        """
        Check if the executor is running.

        Returns:
            True if executor is running
        """
        return self.running

    def get_queue_size(self) -> int:
        """
        Get the number of pending tasks.

        Returns:
            Number of pending tasks
        """
        return self.task_manager.task_queue.size()
