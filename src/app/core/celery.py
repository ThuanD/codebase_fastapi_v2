"""
Celery configuration for background tasks.
"""

from celery import Celery

from src.app.core.config import settings

# Create Celery instance
celery_app = Celery(
    "fastapi_boilerplate",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=["src.app.services.tasks"],
    task_serializer=settings.CELERY_TASK_SERIALIZER,
    accept_content=["json"],
    result_serializer=settings.CELERY_TASK_SERIALIZER,
    timezone="UTC",
)
