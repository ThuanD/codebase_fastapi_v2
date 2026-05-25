"""
Metrics and monitoring endpoints.
"""

from typing import Any

from fastapi import APIRouter, HTTPException, status
from sqlalchemy.orm import Session

from src.app.api.deps import get_database_session_dep
from src.app.core.logging import get_logger
from src.app.services.metrics import metrics_collector

logger = get_logger(__name__)
router = APIRouter()


@router.get("/overview")
async def get_metrics_overview(
    db: Session = get_database_session_dep,
) -> dict[str, Any]:
    """
    Get comprehensive metrics overview.

    Returns all collected metrics including requests, database,
    cache, tasks, and system statistics.
    """
    try:
        metrics = await metrics_collector.get_all_metrics()

        return {
            "status": "success",
            "data": metrics,
            "message": "Metrics retrieved successfully",
        }

    except Exception as e:
        logger.error(f"Error retrieving metrics overview: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve metrics",
        ) from None


@router.get("/requests")
async def get_request_metrics(
    endpoint: str | None = None,
    db: Session = get_database_session_dep,
) -> dict[str, Any]:
    """
    Get HTTP request metrics.

    Args:
        endpoint: Specific endpoint to get metrics for (optional)
    """
    try:
        metrics = metrics_collector.get_request_stats(endpoint)

        return {
            "status": "success",
            "data": metrics,
            "message": f"Request metrics for {endpoint or 'all endpoints'}",
        }

    except Exception as e:
        logger.error(f"Error retrieving request metrics: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve request metrics",
        ) from None


@router.get("/database")
async def get_database_metrics(
    db: Session = get_database_session_dep,
) -> dict[str, Any]:
    """
    Get database performance metrics.

    Returns query counts, durations, and performance statistics.
    """
    try:
        metrics = metrics_collector.get_database_stats()

        return {
            "status": "success",
            "data": metrics,
            "message": "Database metrics retrieved successfully",
        }

    except Exception as e:
        logger.error(f"Error retrieving database metrics: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve database metrics",
        ) from None


@router.get("/cache")
async def get_cache_metrics(
    db: Session = get_database_session_dep,
) -> dict[str, Any]:
    """
    Get cache performance metrics.

    Returns cache hit rates, counts, and efficiency statistics.
    """
    try:
        metrics = metrics_collector.get_cache_stats()

        return {
            "status": "success",
            "data": metrics,
            "message": "Cache metrics retrieved successfully",
        }

    except Exception as e:
        logger.error(f"Error retrieving cache metrics: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve cache metrics",
        ) from None


@router.get("/tasks")
async def get_task_metrics(
    db: Session = get_database_session_dep,
) -> dict[str, Any]:
    """
    Get background task metrics.

    Returns task counts, durations, success rates, and failures.
    """
    try:
        metrics = metrics_collector.get_task_stats()

        return {
            "status": "success",
            "data": metrics,
            "message": "Task metrics retrieved successfully",
        }

    except Exception as e:
        logger.error(f"Error retrieving task metrics: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve task metrics",
        ) from None


@router.get("/system")
async def get_system_metrics(
    db: Session = get_database_session_dep,
) -> dict[str, Any]:
    """
    Get system resource metrics.

    Returns memory usage, CPU usage, and resource statistics.
    """
    try:
        metrics = metrics_collector.get_system_stats()

        return {
            "status": "success",
            "data": metrics,
            "message": "System metrics retrieved successfully",
        }

    except Exception as e:
        logger.error(f"Error retrieving system metrics: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve system metrics",
        ) from None


@router.get("/health")
async def get_metrics_health(
    db: Session = get_database_session_dep,
) -> dict[str, Any]:
    """
    Get metrics collection health status.

    Returns status of metrics collection and any issues.
    """
    try:
        # Check if metrics are being collected
        request_stats = metrics_collector.get_request_stats()
        cache_stats = metrics_collector.get_cache_stats()
        total_requests = request_stats["total_requests"]
        total_cache_requests = cache_stats["total"]

        health_status: dict[str, Any] = {
            "metrics_collection": "active" if total_requests > 0 else "inactive",
            "request_tracking": "active" if total_requests > 0 else "inactive",
            "cache_tracking": "active" if total_cache_requests > 0 else "inactive",
            "total_requests_tracked": total_requests,
            "total_cache_operations": total_cache_requests,
            "status": "healthy",
        }

        # Determine overall health
        if total_requests == 0:
            health_status["status"] = "warning"
            health_status["message"] = "No requests tracked yet"
        elif total_cache_requests == 0:
            health_status["status"] = "warning"
            health_status["message"] = "No cache operations tracked"
        else:
            health_status["message"] = "All metrics systems operational"

        return {
            "status": "success",
            "data": health_status,
            "message": "Metrics health check completed",
        }

    except Exception as e:
        logger.error(f"Error checking metrics health: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to check metrics health",
        ) from None


@router.delete("/reset")
async def reset_metrics(
    db: Session = get_database_session_dep,
) -> dict[str, Any]:
    """
    Reset all collected metrics.

    Use this to clear metrics history and start fresh.
    """
    try:
        metrics_collector.reset_metrics()

        logger.info("Metrics reset successfully")

        return {
            "status": "success",
            "message": "All metrics have been reset",
        }

    except Exception as e:
        logger.error(f"Error resetting metrics: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to reset metrics",
        ) from None
