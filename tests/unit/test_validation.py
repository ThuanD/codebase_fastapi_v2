"""Unit tests for business-rule validators."""

from uuid import uuid4

import pytest

from src.app.interfaces.validation import TaskValidator, UserValidator
from src.app.models.task import TaskPriority, TaskStatus
from src.app.schemas.auth import LoginRequest, RegisterRequest
from src.app.schemas.task import TaskCreate, TaskUpdate
from src.app.schemas.user import UserCreate, UserUpdate

VALID_PASSWORD = "Passw0rd!"


@pytest.fixture
def user_validator() -> UserValidator:
    return UserValidator()


@pytest.fixture
def task_validator() -> TaskValidator:
    return TaskValidator()


class TestValidateEmail:
    def test_valid(self, user_validator: UserValidator) -> None:
        assert user_validator.validate_email("user@example.com").is_success()

    def test_empty(self, user_validator: UserValidator) -> None:
        result = user_validator.validate_email("")
        assert result.is_failure()
        assert "required" in (result.get_error() or "")

    def test_too_long(self, user_validator: UserValidator) -> None:
        email = "a" * 250 + "@example.com"
        assert user_validator.validate_email(email).is_failure()

    def test_bad_format(self, user_validator: UserValidator) -> None:
        assert user_validator.validate_email("not-an-email").is_failure()

    def test_short_domain(self, user_validator: UserValidator) -> None:
        # passes regex but domain shorter than 4 chars
        assert user_validator.validate_email("a@b.c").is_failure()


class TestValidatePassword:
    def test_valid(self, user_validator: UserValidator) -> None:
        assert user_validator.validate_password(VALID_PASSWORD).is_success()

    def test_empty(self, user_validator: UserValidator) -> None:
        assert user_validator.validate_password("").is_failure()

    def test_too_short(self, user_validator: UserValidator) -> None:
        assert user_validator.validate_password("Ab1!").is_failure()

    def test_no_uppercase(self, user_validator: UserValidator) -> None:
        assert user_validator.validate_password("passw0rd!").is_failure()

    def test_no_lowercase(self, user_validator: UserValidator) -> None:
        assert user_validator.validate_password("PASSW0RD!").is_failure()

    def test_no_digit(self, user_validator: UserValidator) -> None:
        assert user_validator.validate_password("Password!").is_failure()

    def test_no_special(self, user_validator: UserValidator) -> None:
        assert user_validator.validate_password("Passw0rd").is_failure()

    def test_too_long(self, user_validator: UserValidator) -> None:
        assert user_validator.validate_password("Aa1!" + "x" * 130).is_failure()

    def test_common_password(self, user_validator: UserValidator) -> None:
        assert user_validator.validate_password("password").is_failure()


class TestValidateUsername:
    def test_valid(self, user_validator: UserValidator) -> None:
        assert user_validator.validate_username("john_doe-1").is_success()

    def test_empty(self, user_validator: UserValidator) -> None:
        assert user_validator.validate_username("").is_failure()

    def test_too_short(self, user_validator: UserValidator) -> None:
        assert user_validator.validate_username("ab").is_failure()

    def test_too_long(self, user_validator: UserValidator) -> None:
        assert user_validator.validate_username("a" * 51).is_failure()

    def test_bad_chars(self, user_validator: UserValidator) -> None:
        assert user_validator.validate_username("bad name!").is_failure()

    def test_leading_symbol(self, user_validator: UserValidator) -> None:
        assert user_validator.validate_username("_john").is_failure()


class TestValidateRegistration:
    def test_valid(self, user_validator: UserValidator) -> None:
        data = RegisterRequest(
            email="user@example.com",
            password=VALID_PASSWORD,
            first_name="John",
            last_name="Doe",
        )
        assert user_validator.validate_registration(data).is_success()

    def test_propagates_password_failure(self, user_validator: UserValidator) -> None:
        data = RegisterRequest(
            email="user@example.com",
            password="weakpass",  # 8 chars, fails strength rules
            first_name="John",
            last_name="Doe",
        )
        result = user_validator.validate_registration(data)
        assert result.is_failure()


class TestValidateLogin:
    def test_valid(self, user_validator: UserValidator) -> None:
        data = LoginRequest(email="user@example.com", password="anything")
        assert user_validator.validate_login(data).is_success()


class TestValidateUserCreate:
    def test_valid(self, user_validator: UserValidator) -> None:
        data = UserCreate(
            email="user@example.com",
            password=VALID_PASSWORD,
            first_name="John",
            last_name="Doe",
        )
        assert user_validator.validate_user_create(data).is_success()


class TestValidateUserUpdate:
    def test_valid_partial(self, user_validator: UserValidator) -> None:
        data = UserUpdate(first_name="Jane")
        assert user_validator.validate_user_update(data).is_success()

    def test_blank_first_name(self, user_validator: UserValidator) -> None:
        data = UserUpdate(first_name="   ")
        assert user_validator.validate_user_update(data).is_failure()

    def test_empty_update_is_ok(self, user_validator: UserValidator) -> None:
        assert user_validator.validate_user_update(UserUpdate()).is_success()


class TestTaskValidator:
    def test_title_valid(self, task_validator: TaskValidator) -> None:
        assert task_validator.validate_title("Write tests").is_success()

    def test_title_blank(self, task_validator: TaskValidator) -> None:
        assert task_validator.validate_title("   ").is_failure()

    def test_title_too_short(self, task_validator: TaskValidator) -> None:
        assert task_validator.validate_title("ab").is_failure()

    def test_description_too_long(self, task_validator: TaskValidator) -> None:
        assert task_validator.validate_description("x" * 2001).is_failure()

    def test_priority_invalid(self, task_validator: TaskValidator) -> None:
        assert task_validator.validate_priority("nope").is_failure()

    def test_priority_valid(self, task_validator: TaskValidator) -> None:
        assert task_validator.validate_priority("high").is_success()

    def test_status_invalid(self, task_validator: TaskValidator) -> None:
        assert task_validator.validate_status("nope").is_failure()

    def test_status_valid(self, task_validator: TaskValidator) -> None:
        assert task_validator.validate_status("completed").is_success()

    def test_task_create_valid(self, task_validator: TaskValidator) -> None:
        data = TaskCreate(
            title="Write tests",
            description="Cover the validators",
            priority=TaskPriority.HIGH,
            status=TaskStatus.PENDING,
            user_id=uuid4(),
        )
        assert task_validator.validate_task_create(data).is_success()

    def test_task_create_bad_title(self, task_validator: TaskValidator) -> None:
        data = TaskCreate(title="ab", user_id=uuid4())
        assert task_validator.validate_task_create(data).is_failure()

    def test_task_update_partial(self, task_validator: TaskValidator) -> None:
        data = TaskUpdate(title="A longer title")
        assert task_validator.validate_task_update(data).is_success()

    def test_task_update_empty_ok(self, task_validator: TaskValidator) -> None:
        assert task_validator.validate_task_update(TaskUpdate()).is_success()
