"""
Application lifecycle management for graceful shutdown.
"""

import asyncio
import signal
import sys
from collections.abc import AsyncGenerator, Callable, Coroutine
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI
from sqlalchemy.ext.asyncio import AsyncEngine

from src.app.core.logging import get_logger
from src.app.services.cache import cache_service

logger = get_logger(__name__)


class GracefulShutdownHandler:
    """Handles graceful shutdown of the application."""

    def __init__(self) -> None:
        """Initialize graceful shutdown handler."""
        self.shutdown_event = asyncio.Event()
        self.shutdown_tasks: list[dict[str, Any]] = []
        self.is_shutting_down = False

    def register_shutdown_task(
        self,
        task_name: str,
        coro: Callable[[], Coroutine[Any, Any, None]],
        timeout: float = 30.0,
    ) -> None:
        """Register a task to run during shutdown."""
        self.shutdown_tasks.append(
            {
                "name": task_name,
                "coro": coro,
                "timeout": timeout,
            }
        )
        logger.info(f"Registered shutdown task: {task_name}")

    async def handle_shutdown(self, signum: int, frame: Any) -> None:
        """Handle shutdown signal."""
        if self.is_shutting_down:
            logger.warning("Shutdown already in progress, ignoring signal")
            return

        self.is_shutting_down = True
        signal_name = signal.Signals(signum).name
        logger.info(f"Received {signal_name} signal, initiating graceful shutdown")

        # Set shutdown event
        self.shutdown_event.set()

        # Run shutdown tasks
        await self._run_shutdown_tasks()

        logger.info("Graceful shutdown completed")
        sys.exit(0)

    async def _run_shutdown_tasks(self) -> None:
        """Run all registered shutdown tasks."""
        if not self.shutdown_tasks:
            logger.info("No shutdown tasks registered")
            return

        logger.info(f"Running {len(self.shutdown_tasks)} shutdown tasks")

        for task in self.shutdown_tasks:
            try:
                logger.info(f"Running shutdown task: {task['name']}")

                # Run task with timeout
                await asyncio.wait_for(
                    task["coro"](),
                    timeout=task["timeout"],
                )

                logger.info(f"Shutdown task completed: {task['name']}")

            except TimeoutError:
                logger.error(f"Shutdown task timed out: {task['name']}")
            except Exception as e:
                logger.error(f"Shutdown task failed: {task['name']} - {e}")

    def setup_signal_handlers(self) -> None:
        """Setup signal handlers for graceful shutdown."""
        # Handle SIGINT (Ctrl+C)
        signal.signal(
            signal.SIGINT,
            lambda signum, frame: asyncio.create_task(self.handle_shutdown(signum, frame)),
        )

        # Handle SIGTERM (docker stop)
        signal.signal(
            signal.SIGTERM,
            lambda signum, frame: asyncio.create_task(self.handle_shutdown(signum, frame)),
        )

        logger.info("Signal handlers for graceful shutdown configured")


class DatabaseManager:
    """Tracks the async engine for shutdown disposal."""

    def __init__(self, engine: AsyncEngine) -> None:
        self.engine = engine

    async def dispose(self) -> None:
        """Dispose of the engine (closes all pool connections)."""
        await self.engine.dispose()
        logger.info("Database engine disposed")


class CacheManager:
    """Manages Redis connections during lifecycle."""

    def __init__(self) -> None:
        """Initialize cache manager."""
        self.redis_connections: list[Any] = []

    def add_connection(self, redis_client: Any) -> None:
        """Add Redis connection to tracking."""
        self.redis_connections.append(redis_client)

    async def close_all_connections(self) -> None:
        """Close all Redis connections."""
        logger.info(f"Closing {len(self.redis_connections)} Redis connections")

        for redis_client in self.redis_connections:
            try:
                await redis_client.close()
                logger.debug("Redis connection closed")
            except Exception as e:
                logger.error(f"Error closing Redis connection: {e}")

        self.redis_connections.clear()
        logger.info("All Redis connections closed")


class BackgroundTaskManager:
    """Manages background tasks during lifecycle."""

    def __init__(self) -> None:
        """Initialize background task manager."""
        self.active_tasks: set[asyncio.Task[Any]] = set()
        self.celery_app: Any = None

    def set_celery_app(self, celery_app: Any) -> None:
        """Set Celery application reference."""
        self.celery_app = celery_app

    def add_task(self, task: asyncio.Task[Any]) -> None:
        """Add task to tracking."""
        self.active_tasks.add(task)

    def remove_task(self, task: asyncio.Task[Any]) -> None:
        """Remove task from tracking."""
        self.active_tasks.discard(task)

    async def wait_for_tasks_completion(self, timeout: float = 30.0) -> None:
        """Wait for active tasks to complete."""
        if not self.active_tasks:
            logger.info("No active background tasks")
            return

        logger.info(f"Waiting for {len(self.active_tasks)} background tasks to complete")

        try:
            # Wait for tasks with timeout
            await asyncio.wait_for(
                asyncio.gather(*self.active_tasks, return_exceptions=True),
                timeout=timeout,
            )
            logger.info("All background tasks completed")

        except TimeoutError:
            logger.warning(f"Background tasks did not complete within {timeout}s")

        # Cancel remaining tasks
        for task in self.active_tasks:
            if not task.done():
                task.cancel()
                logger.debug("Cancelled background task")

    async def shutdown_celery_workers(self) -> None:
        """Shutdown Celery workers gracefully."""
        if not self.celery_app:
            logger.info("No Celery app configured")
            return

        logger.info("Shutting down Celery workers")

        try:
            # Send shutdown signal to workers
            control = self.celery_app.control
            control.shutdown()

            # Wait a bit for graceful shutdown
            await asyncio.sleep(5)

            logger.info("Celery workers shutdown signal sent")

        except Exception as e:
            logger.error(f"Error shutting down Celery workers: {e}")


class HTTPConnectionManager:
    """Manages HTTP connections during lifecycle."""

    def __init__(self) -> None:
        """Initialize HTTP connection manager."""
        self.active_connections: set[Any] = set()

    def add_connection(self, connection: Any) -> None:
        """Add HTTP connection to tracking."""
        self.active_connections.add(connection)

    def remove_connection(self, connection: Any) -> None:
        """Remove HTTP connection from tracking."""
        self.active_connections.discard(connection)

    async def close_all_connections(self) -> None:
        """Close all active HTTP connections."""
        logger.info(f"Closing {len(self.active_connections)} HTTP connections")

        for connection in list(self.active_connections):
            try:
                # Close WebSocket connections if any
                if hasattr(connection, "close"):
                    await connection.close()
                logger.debug("HTTP connection closed")
            except Exception as e:
                logger.error(f"Error closing HTTP connection: {e}")

        self.active_connections.clear()
        logger.info("All HTTP connections closed")


# Global lifecycle managers
shutdown_handler = GracefulShutdownHandler()
database_manager = None
cache_manager = CacheManager()
background_task_manager = BackgroundTaskManager()
http_connection_manager = HTTPConnectionManager()


def initialize_lifecycle_managers() -> None:
    """Initialize lifecycle managers with dependencies."""
    global database_manager
    from src.app.core.database import engine

    database_manager = DatabaseManager(engine)

    # Setup signal handlers
    shutdown_handler.setup_signal_handlers()

    # Register default shutdown tasks
    shutdown_handler.register_shutdown_task(
        "close_http_connections",
        http_connection_manager.close_all_connections,
        timeout=10.0,
    )

    shutdown_handler.register_shutdown_task(
        "wait_background_tasks",
        background_task_manager.wait_for_tasks_completion,
        timeout=30.0,
    )

    shutdown_handler.register_shutdown_task(
        "shutdown_celery_workers",
        background_task_manager.shutdown_celery_workers,
        timeout=15.0,
    )

    shutdown_handler.register_shutdown_task(
        "dispose_database_engine",
        database_manager.dispose,
        timeout=10.0,
    )

    shutdown_handler.register_shutdown_task(
        "close_cache_connections",
        cache_manager.close_all_connections,
        timeout=5.0,
    )

    logger.info("Lifecycle managers initialized")


@asynccontextmanager
async def lifespan_context(app: FastAPI) -> AsyncGenerator[None]:
    """Application lifespan context manager with graceful shutdown."""
    logger.info("Application starting up...")

    try:
        # Startup logic
        await startup_tasks(app)
        yield

    finally:
        # Shutdown logic
        logger.info("Application shutting down...")
        await shutdown_tasks(app)


async def startup_tasks(app: FastAPI) -> None:
    """Run application startup tasks."""
    logger.info("Running startup tasks")

    # Initialize cache connection
    try:
        await cache_service.ping()
        cache_manager.add_connection(cache_service.redis_client)
        logger.info("Cache connection established")
    except Exception as e:
        logger.error(f"Failed to establish cache connection: {e}")

    # Verify DB connectivity and create tables on first boot (dev convenience).
    # In prod, rely on Alembic migrations — Base.metadata.create_all is a
    # safety net only; it does not replace migrations.
    try:
        from src.app.core.database import engine
        from src.app.models import Base

        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info("Database tables verified")

    except Exception as e:
        logger.error(f"Database initialization error: {e}")

    logger.info("Startup tasks completed")


async def shutdown_tasks(app: FastAPI) -> None:
    """Run application shutdown tasks."""
    logger.info("Running shutdown tasks")

    # Save any pending metrics
    try:
        from src.app.services.metrics import metrics_collector

        # Cache final metrics
        await metrics_collector.get_all_metrics()
        logger.info("Metrics saved")
    except Exception as e:
        logger.error(f"Error saving metrics: {e}")

    logger.info("Shutdown tasks completed")
