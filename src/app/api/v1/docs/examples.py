"""
API documentation examples for OpenAPI/Swagger.
"""

from typing import Any

# Authentication Examples
AUTH_EXAMPLES = {
    "Register": {
        "summary": "Register a new user",
        "description": "Create a new user account with email and password",
        "value": {
            "email": "user@example.com",
            "password": "SecurePassword123!",  # nosec B105 — example payload in OpenAPI docs
            "full_name": "John Doe",
        },
    },
    "Login": {
        "summary": "Login with email and password",
        "description": "Authenticate user and receive JWT tokens",
        "value": {
            "email": "user@example.com",
            "password": "SecurePassword123!",  # nosec B105 — example payload in OpenAPI docs
        },
    },
    "RefreshToken": {
        "summary": "Refresh JWT access token",
        "description": "Use refresh token to get new access token",
        "value": {
            "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",  # nosec B105 — example JWT in OpenAPI docs
        },
    },
}

# User Management Examples
USER_EXAMPLES = {
    "GetUsers": {
        "summary": "Get paginated users list",
        "description": "Retrieve users with pagination and filtering",
        "parameters": {
            "page": 1,
            "size": 20,
            "search": "john",
            "active_only": True,
        },
    },
    "CreateUser": {
        "summary": "Create new user (admin only)",
        "description": "Create a new user account",
        "value": {
            "email": "newuser@example.com",
            "full_name": "Jane Smith",
            "is_active": True,
            "is_admin": False,
        },
    },
    "UpdateUser": {
        "summary": "Update user (admin only)",
        "description": "Update user information",
        "value": {
            "full_name": "Jane Doe",
            "is_active": True,
        },
    },
    "DeleteUser": {
        "summary": "Delete user (admin only)",
        "description": "Soft delete user account",
        "parameters": {
            "user_id": "123e4567-e89b-12d3-a456-426614174000",
        },
    },
}

# Background Task Examples
TASK_EXAMPLES = {
    "TriggerTask": {
        "summary": "Trigger background task",
        "description": "Start a background processing task",
        "value": {
            "task_name": "process_data",
            "task_data": {
                "items": ["data1", "data2", "data3"],
                "type": "batch_processing",
            },
        },
    },
    "GetTaskStatus": {
        "summary": "Get task status",
        "description": "Check the status of a background task",
        "parameters": {
            "task_id": "550e8400-e29b-41d4-a716-4466554400000",
        },
    },
    "GetActiveTasks": {
        "summary": "Get active tasks",
        "description": "List currently running background tasks",
        "parameters": {
            "limit": 50,
        },
    },
    "RevokeTask": {
        "summary": "Revoke running task",
        "description": "Cancel or terminate a background task",
        "parameters": {
            "task_id": "550e8400-e29b-41d4-a716-4466554400000",
            "terminate": True,
        },
    },
    "TriggerTaskChain": {
        "summary": "Trigger task chain",
        "description": "Create a chain of dependent tasks",
        "value": {
            "initial_data": "Starting data for chain processing",
        },
    },
    "TriggerTaskGroup": {
        "summary": "Trigger task group",
        "description": "Create a group of parallel tasks",
        "value": {
            "data_items": [
                {"item": "data1", "type": "parallel"},
                {"item": "data2", "type": "parallel"},
                {"item": "data3", "type": "parallel"},
            ],
        },
    },
}

# Error Response Examples
ERROR_EXAMPLES = {
    "ValidationError": {
        "summary": "Validation error",
        "description": "Request validation failed",
        "value": {
            "detail": [
                {
                    "loc": ["body", "email"],
                    "msg": "field required",
                    "type": "value_error.missing",
                }
            ],
        },
    },
    "AuthenticationError": {
        "summary": "Authentication failed",
        "description": "Invalid credentials or token",
        "value": {
            "detail": "Invalid email or password",
            "status_code": 401,
        },
    },
    "AuthorizationError": {
        "summary": "Authorization failed",
        "description": "Insufficient permissions",
        "value": {
            "detail": "Admin access required",
            "status_code": 403,
        },
    },
    "NotFoundError": {
        "summary": "Resource not found",
        "description": "Requested resource doesn't exist",
        "value": {
            "detail": "User not found",
            "status_code": 404,
        },
    },
    "ServerError": {
        "summary": "Internal server error",
        "description": "Unexpected server error",
        "value": {
            "detail": "Internal server error",
            "status_code": 500,
        },
    },
}

# Success Response Examples
SUCCESS_EXAMPLES = {
    "UserCreated": {
        "summary": "User created successfully",
        "description": "New user account created",
        "value": {
            "id": "123e4567-e89b-12d3-a456-426614174000",
            "email": "newuser@example.com",
            "full_name": "Jane Smith",
            "is_active": True,
            "is_admin": False,
            "created_at": "2024-01-01T00:00:00Z",
            "updated_at": "2024-01-01T00:00:00Z",
        },
    },
    "TaskTriggered": {
        "summary": "Task triggered successfully",
        "description": "Background task started",
        "value": {
            "task_id": "550e8400-e29b-41d4-a716-4466554400000",
            "task_name": "process_data",
            "status": "triggered",
            "message": "Task process_data triggered successfully",
        },
    },
    "UsersList": {
        "summary": "Users retrieved successfully",
        "description": "Paginated users list",
        "value": {
            "items": [
                {
                    "id": "123e4567-e89b-12d3-a456-426614174000",
                    "email": "user1@example.com",
                    "full_name": "John Doe",
                    "is_active": True,
                    "created_at": "2024-01-01T00:00:00Z",
                },
                {
                    "id": "456e7890-f12c-34d5-b678-527819285000",
                    "email": "user2@example.com",
                    "full_name": "Jane Smith",
                    "is_active": True,
                    "created_at": "2024-01-01T00:00:00Z",
                },
            ],
            "total": 2,
            "page": 1,
            "size": 20,
            "pages": 1,
        },
    },
}

# Common Headers Examples
HEADER_EXAMPLES = {
    "Authorization": {
        "summary": "JWT token authorization",
        "description": "Bearer token for authenticated requests",
        "value": {
            "Authorization": "Bearer eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
        },
    },
    "ContentType": {
        "summary": "Content type specification",
        "description": "API request/response content type",
        "value": {
            "Content-Type": "application/json",
        },
    },
    "Accept": {
        "summary": "Response format preference",
        "description": "Preferred response format",
        "value": {
            "Accept": "application/json",
        },
    },
}


def get_auth_example(name: str) -> dict[str, Any]:
    """Get authentication example by name."""
    return AUTH_EXAMPLES.get(name, {})


def get_user_example(name: str) -> dict[str, Any]:
    """Get user management example by name."""
    return USER_EXAMPLES.get(name, {})


def get_task_example(name: str) -> dict[str, Any]:
    """Get background task example by name."""
    return TASK_EXAMPLES.get(name, {})


def get_error_example(name: str) -> dict[str, Any]:
    """Get error response example by name."""
    return ERROR_EXAMPLES.get(name, {})


def get_success_example(name: str) -> dict[str, Any]:
    """Get success response example by name."""
    return SUCCESS_EXAMPLES.get(name, {})


def get_header_example(name: str) -> dict[str, Any]:
    """Get header example by name."""
    return HEADER_EXAMPLES.get(name, {})
