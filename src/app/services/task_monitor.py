"""
Task status monitoring service for Celery tasks.
"""

from typing import Any

from celery.result import AsyncResult

from src.app.core.celery import celery_app
from src.app.core.logging import get_logger

logger = get_logger(__name__)


class TaskMonitorService:
    """Service for monitoring and managing Celery tasks."""

    def __init__(self) -> None:
        """Initialize task monitor service."""
        self.logger = get_logger(__name__)

    def get_task_status(self, task_id: str) -> dict[str, Any]:
        """
        Get the status of a specific task.

        Args:
            task_id: Celery task ID

        Returns:
            Task status information
        """
        try:
            result = AsyncResult(task_id)

            if result.state:
                status_info = {
                    "task_id": task_id,
                    "state": result.state,
                    "status": self._get_human_readable_status(result.state),
                    "progress": self._get_task_progress(result),
                    "result": result.result if result.ready() else None,
                    "error": str(result.info) if result.failed() else None,
                    "date_done": result.date_done if result.ready() else None,
                    "traceback": result.traceback if result.failed() else None,
                }
            else:
                status_info = {
                    "task_id": task_id,
                    "state": "UNKNOWN",
                    "status": "Task not found",
                    "progress": 0,
                    "result": None,
                    "error": "Task ID not found",
                    "date_done": None,
                    "traceback": None,
                }

            self.logger.info(f"Retrieved status for task {task_id}: {result.state}")
            return status_info

        except Exception as e:
            self.logger.error(f"Error getting task status {task_id}: {e}")
            return {
                "task_id": task_id,
                "state": "ERROR",
                "status": "Error retrieving status",
                "progress": 0,
                "result": None,
                "error": str(e),
                "date_done": None,
                "traceback": None,
            }

    def get_active_tasks(self, limit: int = 50) -> dict[str, Any]:
        """
        Get list of currently active tasks.

        Args:
            limit: Maximum number of tasks to return

        Returns:
            Dictionary with active tasks information
        """
        try:
            # Get active tasks using Celery inspect
            inspect = celery_app.control.inspect()
            active_tasks = inspect.active()

            tasks_list: list[dict[str, Any]] = []
            tasks_info: dict[str, Any] = {
                "total_active": len(active_tasks) if active_tasks else 0,
                "limit": limit,
                "tasks": tasks_list,
            }

            if active_tasks:
                for task_id, task_info in list(active_tasks.items())[:limit]:
                    task_data = {
                        "task_id": task_id,
                        "name": task_info.get("name", "Unknown"),
                        "state": task_info.get("state", "UNKNOWN"),
                        "args": task_info.get("args", []),
                        "kwargs": task_info.get("kwargs", {}),
                        "time_start": task_info.get("time_start"),
                        "worker": task_info.get("hostname", "Unknown"),
                    }
                    tasks_info["tasks"].append(task_data)

            self.logger.info(f"Retrieved {len(tasks_info['tasks'])} active tasks")
            return tasks_info

        except Exception as e:
            self.logger.error(f"Error getting active tasks: {e}")
            return {
                "total_active": 0,
                "limit": limit,
                "tasks": [],
                "error": str(e),
            }

    def get_task_statistics(self) -> dict[str, Any]:
        """
        Get overall task statistics.

        Returns:
            Dictionary with task statistics
        """
        try:
            inspect = celery_app.control.inspect()
            stats = inspect.stats()

            if stats:
                statistics = {
                    "total_workers": len(stats) if stats else 0,
                    "active_workers": len([w for w in stats.values() if w.get("active")]),
                    "total_tasks": sum(w.get("total") for w in stats.values() if w.get("total")),
                    "active_tasks": sum(w.get("active") for w in stats.values() if w.get("active")),
                    "worker_details": stats,
                }
            else:
                statistics = {
                    "total_workers": 0,
                    "active_workers": 0,
                    "total_tasks": 0,
                    "active_tasks": 0,
                    "worker_details": {},
                }

            self.logger.info(
                f"Retrieved task statistics: {statistics['total_workers']} workers, "
                f"{statistics['active_tasks']} active"
            )
            return statistics

        except Exception as e:
            self.logger.error(f"Error getting task statistics: {e}")
            return {
                "total_workers": 0,
                "active_workers": 0,
                "total_tasks": 0,
                "active_tasks": 0,
                "error": str(e),
            }

    def revoke_task(self, task_id: str, terminate: bool = False) -> dict[str, Any]:
        """
        Revoke or terminate a running task.

        Args:
            task_id: Celery task ID
            terminate: Whether to terminate (True) or just revoke (False)

        Returns:
            Task revocation result
        """
        try:
            self.logger.info(f"Revoking task {task_id}, terminate={terminate}")

            celery_app.control.revoke(task_id, terminate=terminate)

            result = {
                "task_id": task_id,
                "revoked": True,
                "terminated": terminate,
                "status": "revoked" if not terminate else "terminated",
                "message": (f"Task {'terminated' if terminate else 'revoked'} successfully"),
            }

            self.logger.info(f"Task {task_id} {result['status']}")
            return result

        except Exception as e:
            self.logger.error(f"Error revoking task {task_id}: {e}")
            return {
                "task_id": task_id,
                "revoked": False,
                "terminated": False,
                "status": "error",
                "error": str(e),
            }

    def _get_human_readable_status(self, state: str) -> str:
        """
        Convert Celery state to human-readable status.

        Args:
            state: Celery task state

        Returns:
            Human-readable status string
        """
        status_map = {
            "PENDING": "Waiting to start",
            "STARTED": "Running",
            "SUCCESS": "Completed successfully",
            "FAILURE": "Failed",
            "RETRY": "Retrying",
            "REVOKED": "Cancelled",
            "IGNORED": "Ignored",
        }

        return status_map.get(state, f"Unknown state: {state}")

    def _get_task_progress(self, result: AsyncResult) -> int:
        """
        Estimate task progress based on state and metadata.

        Args:
            result: AsyncResult object

        Returns:
            Progress percentage (0-100)
        """
        if result.state == "SUCCESS":
            return 100
        elif result.state == "FAILURE":
            return 100
        elif result.state == "STARTED":
            return 50  # Estimate
        elif result.state == "PENDING":
            return 0
        else:
            return 25  # Unknown state
