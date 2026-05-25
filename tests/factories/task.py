"""Task factory for generating test data."""

from __future__ import annotations

import factory

from src.app.models.task import Task, TaskPriority, TaskStatus


class TaskFactory(factory.Factory):
    """Factory for creating Task instances in tests."""

    class Meta:
        model = Task

    title = factory.Sequence(lambda n: f"Task {n}")
    description = factory.Faker("sentence")
    status = TaskStatus.PENDING
    priority = TaskPriority.MEDIUM
    due_date = None
    user_id = factory.LazyFunction(lambda: __import__("uuid").uuid4())
