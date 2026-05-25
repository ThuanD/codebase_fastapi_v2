"""API router for v1 endpoints."""

from fastapi import APIRouter

from src.app.api.v1.endpoints import auth, health, metrics, tasks, users

api_router = APIRouter()
api_router.include_router(health.router, prefix="/health", tags=["Health"])
api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(users.router, prefix="/users", tags=["Users"])
api_router.include_router(metrics.router, prefix="/metrics", tags=["Metrics"])
api_router.include_router(tasks.router, prefix="/tasks", tags=["Background Tasks"])
