"""User factory for generating test data."""

from __future__ import annotations

import factory

from src.app.core.security import get_password_hash
from src.app.models.user import User


class UserFactory(factory.Factory):
    """Factory for creating User instances in tests."""

    class Meta:
        model = User

    email = factory.Sequence(lambda n: f"user{n}@example.com")
    password_hash = factory.LazyFunction(lambda: get_password_hash("TestPass1!"))
    first_name = factory.Faker("first_name")
    last_name = factory.Faker("last_name")
    is_active = True
    is_verified = False

    class Params:
        inactive = factory.Trait(is_active=False)
        verified = factory.Trait(is_verified=True)
