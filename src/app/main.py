"""
FastAPI application entry point with clean architecture.
"""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from prometheus_fastapi_instrumentator import Instrumentator

from src.app.api.v1.router import api_router
from src.app.core.celery import celery_app
from src.app.core.config import settings
from src.app.core.exceptions import register_exception_handlers
from src.app.core.lifecycle import (
    background_task_manager,
    initialize_lifecycle_managers,
    lifespan_context,
)
from src.app.core.logging import configure_logging, get_logger
from src.app.middleware.audit import AuditMiddleware
from src.app.middleware.correlation import CorrelationMiddleware
from src.app.middleware.graceful_shutdown import (
    GracefulShutdownMiddleware,
    RequestTimeoutMiddleware,
)
from src.app.middleware.metrics import MetricsMiddleware
from src.app.middleware.rate_limit import RateLimitMiddleware
from src.app.middleware.security import SecurityMiddleware
from src.app.middleware.validation import ValidationMiddleware

# Configure logging
configure_logging()
logger = get_logger(__name__)

# Initialize lifecycle managers
initialize_lifecycle_managers()

# Set Celery app for background task manager
background_task_manager.set_celery_app(celery_app)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
    """Manage application lifespan with graceful shutdown."""
    async with lifespan_context(app):
        yield


# Create FastAPI application
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="A modern FastAPI boilerplate with clean architecture",
    debug=settings.DEBUG,
    lifespan=lifespan,
)

# Register global exception handlers
register_exception_handlers(app)

# Add graceful shutdown middleware first (highest priority)
app.add_middleware(GracefulShutdownMiddleware)

# Add request timeout middleware
app.add_middleware(RequestTimeoutMiddleware, shutdown_timeout=30.0)

# Add security middleware
app.add_middleware(SecurityMiddleware)

# Add correlation ID middleware
app.add_middleware(CorrelationMiddleware)

# Add audit middleware
app.add_middleware(AuditMiddleware)

# Add metrics middleware
app.add_middleware(MetricsMiddleware)

# Add validation middleware
app.add_middleware(ValidationMiddleware)

# Add rate-limit middleware (per-IP, Redis-backed; fails open on cache outage)
app.add_middleware(RateLimitMiddleware)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=settings.ALLOWED_METHODS,
    allow_headers=settings.ALLOWED_HEADERS,
)

# Add trusted host middleware
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["*"])

# Include API router
app.include_router(api_router, prefix="/api/v1")

# Expose Prometheus scrape endpoint at /metrics.
# Excludes the scrape endpoint itself and the liveness probe from RED
# metrics to keep the time series clean.
Instrumentator(
    excluded_handlers=["/metrics", "/api/v1/health/live"],
).instrument(app).expose(app, endpoint="/metrics", include_in_schema=False)


@app.get("/")
async def root() -> dict[str, str]:
    """Root endpoint."""
    return {
        "message": f"Welcome to {settings.APP_NAME}",
        "version": settings.APP_VERSION,
        "docs": "/docs",
    }
