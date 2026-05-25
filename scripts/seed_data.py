#!/usr/bin/env python3
"""
Database seeding script for FastAPI boilerplate.
Creates initial data for development and testing.
"""

import asyncio
import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# ruff: noqa: E402
from src.app.core.database import get_database_session
from src.app.core.logging import configure_logging, get_logger
from src.app.core.security import get_password_hash
from src.app.models.role import Role
from src.app.models.user import User
from src.app.models.user_role import UserRole
from src.app.repositories.role import RoleRepository
from src.app.repositories.user import UserRepository
from src.app.repositories.user_role import UserRoleRepository

# Configure logging
configure_logging()
logger = get_logger(__name__)


class DatabaseSeeder:
    """Database seeding utility."""

    def __init__(self):
        """Initialize database seeder."""
        self.db = next(get_database_session())
        self.user_repo = UserRepository(self.db)
        self.role_repo = RoleRepository(self.db)
        self.user_role_repo = UserRoleRepository(self.db)

    async def seed_all(self):
        """Seed all initial data."""
        logger.info("Starting database seeding...")

        try:
            # Seed roles first
            await self.seed_roles()

            # Seed users
            await self.seed_users()

            # Seed user roles
            await self.seed_user_roles()

            logger.info("Database seeding completed successfully!")

        except Exception as e:
            logger.error(f"Database seeding failed: {e}")
            self.db.rollback()
            raise
        finally:
            self.db.close()

    async def seed_roles(self):
        """Seed initial roles."""
        logger.info("Seeding roles...")

        roles_data = [
            {
                "name": "admin",
                "description": "System administrator with full access",
                "is_active": True,
            },
            {
                "name": "user",
                "description": "Regular user with standard access",
                "is_active": True,
            },
            {
                "name": "moderator",
                "description": "Content moderator with limited admin access",
                "is_active": True,
            },
            {
                "name": "viewer",
                "description": "Read-only access user",
                "is_active": True,
            },
        ]

        for role_data in roles_data:
            existing_role = self.role_repo.get_by_name(role_data["name"])
            if not existing_role:
                role = Role(**role_data)
                self.role_repo.create(role)
                logger.info(f"Created role: {role_data['name']}")
            else:
                logger.info(f"Role already exists: {role_data['name']}")

        self.db.commit()

    async def seed_users(self):
        """Seed initial users."""
        logger.info("Seeding users...")

        users_data = [
            {
                "email": "admin@example.com",
                "full_name": "System Administrator",
                "password": "Admin123!",
                "is_active": True,
                "is_admin": True,
            },
            {
                "email": "john.doe@example.com",
                "full_name": "John Doe",
                "password": "User123!",
                "is_active": True,
                "is_admin": False,
            },
            {
                "email": "jane.smith@example.com",
                "full_name": "Jane Smith",
                "password": "User123!",
                "is_active": True,
                "is_admin": False,
            },
            {
                "email": "bob.wilson@example.com",
                "full_name": "Bob Wilson",
                "password": "User123!",
                "is_active": True,
                "is_admin": False,
            },
            {
                "email": "alice.brown@example.com",
                "full_name": "Alice Brown",
                "password": "User123!",
                "is_active": False,  # Inactive user for testing
                "is_admin": False,
            },
            {
                "email": "charlie.davis@example.com",
                "full_name": "Charlie Davis",
                "password": "User123!",
                "is_active": True,
                "is_admin": False,
            },
        ]

        for user_data in users_data:
            existing_user = self.user_repo.get_by_email(user_data["email"])
            if not existing_user:
                # Hash password
                user_data["password"] = get_password_hash(user_data["password"])

                user = User(**user_data)
                self.user_repo.create(user)
                logger.info(f"Created user: {user_data['email']}")
            else:
                logger.info(f"User already exists: {user_data['email']}")

        self.db.commit()

    async def seed_user_roles(self):
        """Seed user role assignments."""
        logger.info("Seeding user roles...")

        # Get all users and roles
        admin_user = self.user_repo.get_by_email("admin@example.com")
        john_user = self.user_repo.get_by_email("john.doe@example.com")
        jane_user = self.user_repo.get_by_email("jane.smith@example.com")
        bob_user = self.user_repo.get_by_email("bob.wilson@example.com")
        alice_user = self.user_repo.get_by_email("alice.brown@example.com")
        charlie_user = self.user_repo.get_by_email("charlie.davis@example.com")

        admin_role = self.role_repo.get_by_name("admin")
        user_role = self.role_repo.get_by_name("user")
        moderator_role = self.role_repo.get_by_name("moderator")
        viewer_role = self.role_repo.get_by_name("viewer")

        # Role assignments
        role_assignments = [
            # Admin gets admin role
            (admin_user, admin_role) if admin_user and admin_role else None,
            # John gets user and moderator roles
            (john_user, user_role) if john_user and user_role else None,
            (john_user, moderator_role) if john_user and moderator_role else None,
            # Jane gets user role
            (jane_user, user_role) if jane_user and user_role else None,
            # Bob gets viewer role
            (bob_user, viewer_role) if bob_user and viewer_role else None,
            # Alice gets user role (but inactive)
            (alice_user, user_role) if alice_user and user_role else None,
            # Charlie gets user role
            (charlie_user, user_role) if charlie_user and user_role else None,
        ]

        for user, role in role_assignments:
            if user and role:
                existing_assignment = self.user_role_repo.get_user_role(user.id, role.id)
                if not existing_assignment:
                    user_role_assignment = UserRole(
                        user_id=user.id,
                        role_id=role.id,
                        assigned_by=admin_user.id if admin_user else user.id,
                    )
                    self.user_role_repo.create(user_role_assignment)
                    logger.info(f"Assigned role {role.name} to user {user.email}")
                else:
                    logger.info(f"Role {role.name} already assigned to user {user.email}")

        self.db.commit()

    async def clear_all(self):
        """Clear all seeded data."""
        logger.info("Clearing seeded data...")

        try:
            # Clear in reverse order of dependencies
            self.user_role_repo.delete_all()
            self.user_repo.delete_all()
            self.role_repo.delete_all()

            logger.info("Seeded data cleared successfully!")

        except Exception as e:
            logger.error(f"Failed to clear seeded data: {e}")
            self.db.rollback()
            raise
        finally:
            self.db.close()


async def main():
    """Main seeding function."""
    import argparse

    parser = argparse.ArgumentParser(description="Database seeding script")
    parser.add_argument(
        "--clear",
        action="store_true",
        help="Clear all seeded data before seeding",
    )
    parser.add_argument(
        "--only-clear",
        action="store_true",
        help="Only clear seeded data, don't seed new data",
    )

    args = parser.parse_args()

    seeder = DatabaseSeeder()

    if args.clear or args.only_clear:
        await seeder.clear_all()
        if args.only_clear:
            return

    await seeder.seed_all()


if __name__ == "__main__":
    asyncio.run(main())
