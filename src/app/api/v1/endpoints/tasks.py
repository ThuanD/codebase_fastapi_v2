"""
Task management endpoints for background processing.
"""

from typing import Any

from fastapi import APIRouter, HTTPException, Query, status
from sqlalchemy.orm import Session

from src.app.api.deps import get_database_session_dep
from src.app.core.celery import celery_app
from src.app.core.logging import get_logger
from src.app.services.task_monitor import TaskMonitorService

logger = get_logger(__name__)
router = APIRouter()


@router.post("/trigger", status_code=status.HTTP_202_ACCEPTED)
async def trigger_background_task(
    task_name: str,
    task_data: dict[str, Any],
    db: Session = get_database_session_dep,
) -> dict[str, Any]:
    """
    Trigger a background task.

    Args:
        task_name: Name of the task to trigger
        task_data: Data to pass to the task

    Returns:
        Task trigger result
    """
    try:
        # Map task names to actual task functions
        task_map = {
            "process_data": "src.services.tasks.process_data_task",
            "send_email": "src.services.tasks.send_email_task",
            "generate_report": "src.services.tasks.generate_report_task",
            "cleanup": "src.services.tasks.cleanup_task",
        }

        task_function = task_map.get(task_name)
        if not task_function:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unknown task: {task_name}",
            )

        # Trigger the task
        task = celery_app.send_task(task_function, kwargs=task_data)

        result = {
            "task_id": task.id,
            "task_name": task_name,
            "status": "triggered",
            "message": f"Task {task_name} triggered successfully",
        }

        logger.info(f"Background task triggered: {task_name} (ID: {task.id})")
        return result

    except Exception as e:
        logger.error(f"Error triggering task {task_name}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to trigger background task",
        ) from None


@router.get("/status/{task_id}")
async def get_task_status(
    task_id: str,
    db: Session = get_database_session_dep,
) -> dict[str, Any]:
    """
    Get the status of a background task.

    Args:
        task_id: Celery task ID

    Returns:
        Task status information
    """
    try:
        task_monitor = TaskMonitorService()
        status_data = task_monitor.get_task_status(task_id)

        logger.info(f"Retrieved status for task {task_id}: {status_data['state']}")
        return status_data

    except Exception as e:
        logger.error(f"Error getting task status {task_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve task status",
        ) from None


@router.get("/active")
async def get_active_tasks(
    limit: int = Query(50, ge=1, le=100, description="Maximum number of tasks to return"),
    db: Session = get_database_session_dep,
) -> dict[str, Any]:
    """
    Get list of currently active background tasks.

    Args:
        limit: Maximum number of tasks to return

    Returns:
        Active tasks information
    """
    try:
        task_monitor = TaskMonitorService()
        active_tasks = task_monitor.get_active_tasks(limit)

        logger.info(f"Retrieved {active_tasks['total_active']} active tasks")
        return active_tasks

    except Exception as e:
        logger.error(f"Error getting active tasks: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve active tasks",
        ) from None


@router.get("/statistics")
async def get_task_statistics(
    db: Session = get_database_session_dep,
) -> dict[str, Any]:
    """
    Get overall task statistics.

    Returns:
        Task statistics
    """
    try:
        task_monitor = TaskMonitorService()
        stats = task_monitor.get_task_statistics()

        logger.info("Retrieved task statistics")
        return stats

    except Exception as e:
        logger.error(f"Error getting task statistics: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve task statistics",
        ) from None


@router.post("/revoke/{task_id}")
async def revoke_task(
    task_id: str,
    terminate: bool = Query(
        False, description="Whether to terminate (True) or just revoke (False)"
    ),
    db: Session = get_database_session_dep,
) -> dict[str, Any]:
    """
    Revoke or terminate a running background task.

    Args:
        task_id: Celery task ID
        terminate: Whether to terminate (True) or just revoke (False)

    Returns:
        Task revocation result
    """
    try:
        task_monitor = TaskMonitorService()
        result = task_monitor.revoke_task(task_id, terminate)

        logger.info(f"Task {task_id} {result['status']}")
        return result

    except Exception as e:
        logger.error(f"Error revoking task {task_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to revoke task",
        ) from None


@router.post("/chain")
async def trigger_task_chain(
    initial_data: str,
    db: Session = get_database_session_dep,
) -> dict[str, Any]:
    """
    Trigger a chain of background tasks.

    Args:
        initial_data: Initial data for the first task in chain

    Returns:
        Task chain trigger result
    """
    try:
        from src.app.services.tasks import create_task_chain

        # Create and trigger task chain
        task_chain = create_task_chain(initial_data)
        chain_result = task_chain()

        result = {
            "chain_id": str(chain_result.id),
            "initial_data": initial_data,
            "status": "triggered",
            "message": "Task chain triggered successfully",
            "tasks_count": len(chain_result.tasks),
        }

        logger.info(f"Task chain triggered with {len(chain_result.tasks)} tasks")
        return result

    except Exception as e:
        logger.error(f"Error triggering task chain: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to trigger task chain",
        ) from None


@router.post("/group")
async def trigger_task_group(
    data_items: list[str],
    db: Session = get_database_session_dep,
) -> dict[str, Any]:
    """
    Trigger a group of parallel background tasks.

    Args:
        data_items: List of data items to process in parallel

    Returns:
        Task group trigger result
    """
    try:
        from src.app.services.tasks import create_task_group

        # Create and trigger task group
        task_group = create_task_group(data_items)
        group_result = task_group()

        result = {
            "group_id": str(group_result.id),
            "items_count": len(data_items),
            "status": "triggered",
            "message": "Task group triggered successfully",
            "tasks_count": len(group_result.tasks),
        }

        logger.info(f"Task group triggered with {len(group_result.tasks)} parallel tasks")
        return result

    except Exception as e:
        logger.error(f"Error triggering task group: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to trigger task group",
        ) from None
