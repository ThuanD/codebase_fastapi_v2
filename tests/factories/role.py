"""Role factory for generating test data."""

from __future__ import annotations

import factory

from src.app.models.role import Role


class RoleFactory(factory.Factory):
    """Factory for creating Role instances in tests."""

    class Meta:
        model = Role

    name = factory.Sequence(lambda n: f"role-{n}")
    description = factory.Faker("sentence")
    is_active = True
