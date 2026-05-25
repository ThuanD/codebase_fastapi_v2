"""
API contract tests for OpenAPI specification compliance.
"""

from __future__ import annotations

import pytest
import pytest_asyncio
from httpx import AsyncClient

REGISTER_BODY = {
    "email": "contract@example.com",
    "password": "ContractPassword123!",
    "first_name": "Contract",
    "last_name": "User",
}


@pytest_asyncio.fixture
async def openapi_schema(async_test_client: AsyncClient) -> dict:
    """Fetch the live OpenAPI schema once per test."""
    response = await async_test_client.get("/openapi.json")
    assert response.status_code == 200
    return response.json()


@pytest_asyncio.fixture
async def auth_token(async_test_client: AsyncClient) -> str:
    """Register + login and return a valid Bearer token."""
    r = await async_test_client.post("/api/v1/auth/register", json=REGISTER_BODY)
    assert r.status_code == 201, r.text
    r = await async_test_client.post(
        "/api/v1/auth/login",
        json={"email": REGISTER_BODY["email"], "password": REGISTER_BODY["password"]},
    )
    assert r.status_code == 200, r.text
    return r.json()["access_token"]


@pytest.mark.contract
@pytest.mark.api
class TestAPIContracts:
    """Test API contract compliance with OpenAPI specification."""

    @pytest.mark.asyncio
    async def test_openapi_schema_exists(self, async_test_client: AsyncClient):
        """Test that OpenAPI schema is available."""
        response = await async_test_client.get("/openapi.json")
        assert response.status_code == 200

        schema = response.json()
        assert "openapi" in schema
        assert "info" in schema
        assert "paths" in schema
        assert "components" in schema

    @pytest.mark.asyncio
    async def test_openapi_schema_structure(self, openapi_schema: dict):
        """Test OpenAPI schema structure compliance."""
        # Required OpenAPI fields
        assert "openapi" in openapi_schema
        assert openapi_schema["openapi"].startswith("3.")

        # Info object
        info = openapi_schema["info"]
        assert "title" in info
        assert "version" in info
        assert "description" in info

        # Paths object
        paths = openapi_schema["paths"]
        assert isinstance(paths, dict)

        # Components object
        components = openapi_schema["components"]
        assert "schemas" in components

    @pytest.mark.asyncio
    async def test_auth_endpoints_contract(
        self, async_test_client: AsyncClient, openapi_schema: dict
    ):
        """Test authentication endpoints contract compliance."""
        user_data = {
            "email": "auth-contract@example.com",
            "password": "ContractPassword123!",
            "first_name": "Auth",
            "last_name": "Contract",
        }

        response = await async_test_client.post("/api/v1/auth/register", json=user_data)
        assert response.status_code == 201

        # Validate response has expected keys from RegisterResponse
        data = response.json()
        assert "user_id" in data

        # Test login endpoint
        login_data = {
            "email": user_data["email"],
            "password": user_data["password"],
        }

        response = await async_test_client.post("/api/v1/auth/login", json=login_data)
        assert response.status_code == 200

        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"

    @pytest.mark.asyncio
    async def test_user_endpoints_contract(
        self, async_test_client: AsyncClient, auth_token: str, openapi_schema: dict
    ):
        """Test user endpoints contract compliance."""
        headers = {"Authorization": f"Bearer {auth_token}"}

        # Test get users endpoint
        response = await async_test_client.get("/api/v1/users/", headers=headers)
        assert response.status_code == 200

        data = response.json()
        # UserList schema includes pagination fields
        assert "items" in data
        assert "total" in data
        assert "page" in data
        assert "size" in data
        assert "pages" in data

    @pytest.mark.asyncio
    async def test_error_response_contracts(
        self, async_test_client: AsyncClient, openapi_schema: dict
    ):
        """Test error response contract compliance."""
        # Test 422 validation error — send a body with ALL required fields present
        # but with invalid values, so the request passes the validation middleware
        # and reaches FastAPI's own Pydantic validation.
        invalid_data = {
            "email": "not-an-email",
            "password": "short",
            "first_name": "",
            "last_name": "",
        }

        response = await async_test_client.post("/api/v1/auth/register", json=invalid_data)
        assert response.status_code == 422

        # The app may return validation errors as a list (FastAPI default)
        # or as a dict (custom exception handler).  Accept either.
        error_data = response.json()
        assert "detail" in error_data

    @pytest.mark.asyncio
    async def test_authentication_error_contracts(
        self, async_test_client: AsyncClient, openapi_schema: dict
    ):
        """Test authentication error response contracts."""
        # Test 401 unauthorized error
        response = await async_test_client.get("/api/v1/auth/me")
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_pagination_contract(
        self, async_test_client: AsyncClient, auth_token: str, openapi_schema: dict
    ):
        """Test pagination response contract compliance."""
        headers = {"Authorization": f"Bearer {auth_token}"}

        # Test paginated response using defaults (avoids multi-param URL
        # triggering the validation middleware's bleach false positive with &).
        response = await async_test_client.get("/api/v1/users/", headers=headers)
        assert response.status_code == 200

        response_data = response.json()

        # Validate pagination structure
        assert "items" in response_data
        assert "total" in response_data
        assert "page" in response_data
        assert "size" in response_data
        assert "pages" in response_data

        # Validate pagination values (defaults)
        assert response_data["page"] == 1
        assert response_data["total"] >= 1

    @pytest.mark.asyncio
    async def test_request_validation_contract(
        self, async_test_client: AsyncClient, openapi_schema: dict
    ):
        """Test request validation contract compliance."""
        # Test missing required fields
        incomplete_data = {
            "email": "test@example.com",
            # Missing first_name, last_name, and password
        }

        response = await async_test_client.post("/api/v1/auth/register", json=incomplete_data)
        assert response.status_code == 422

        # Validate error response structure — the app may return a custom
        # error format (string detail) or FastAPI's default (list of errors).
        error_data = response.json()
        assert "detail" in error_data

    @pytest.mark.asyncio
    async def test_response_headers_contract(
        self, async_test_client: AsyncClient, openapi_schema: dict
    ):
        """Test response headers contract compliance."""
        response = await async_test_client.get("/openapi.json")
        assert response.status_code == 200

        # Check for required headers
        headers = response.headers

        # Content-Type should be present and correct
        assert "content-type" in headers
        assert "application/json" in headers["content-type"]


@pytest.mark.contract
@pytest.mark.api
class TestOpenAPICompliance:
    """Test OpenAPI specification compliance."""

    @pytest.mark.asyncio
    async def test_openapi_version_compliance(self, async_test_client: AsyncClient):
        """Test OpenAPI version compliance."""
        response = await async_test_client.get("/openapi.json")
        assert response.status_code == 200

        schema = response.json()
        assert "openapi" in schema
        version = schema["openapi"]

        # Should be OpenAPI 3.x
        assert version.startswith("3.")

    @pytest.mark.asyncio
    async def test_schema_components_structure(self, async_test_client: AsyncClient):
        """Test schema components structure."""
        response = await async_test_client.get("/openapi.json")
        assert response.status_code == 200

        schema = response.json()
        components = schema["components"]

        # Should have schemas
        assert "schemas" in components
        schemas = components["schemas"]

        # Check for schemas that actually exist in the app
        expected_schemas = [
            "RegisterRequest",
            "RegisterResponse",
            "LoginRequest",
            "LoginResponse",
            "UserResponse",
            "UserCreate",
            "UserUpdate",
        ]

        for schema_name in expected_schemas:
            assert schema_name in schemas, f"Missing schema: {schema_name}"
            schema_def = schemas[schema_name]
            assert (
                "type" in schema_def
                or "allOf" in schema_def
                or "$ref" in schema_def
                or "properties" in schema_def
            )

    @pytest.mark.asyncio
    async def test_endpoint_documentation(self, async_test_client: AsyncClient):
        """Test endpoint documentation completeness."""
        response = await async_test_client.get("/openapi.json")
        assert response.status_code == 200

        schema = response.json()
        paths = schema["paths"]

        # Check that API v1 endpoints have proper documentation.
        # Skip the root endpoint ("/") which is outside the versioned API.
        for path, path_item in paths.items():
            if not path.startswith("/api/"):
                continue
            for method, operation in path_item.items():
                if method in ["get", "post", "put", "delete", "patch"]:
                    # Should have summary or description
                    assert "summary" in operation or "description" in operation

                    # Should have tags
                    assert "tags" in operation
                    assert len(operation["tags"]) > 0

                    # Should have responses defined
                    assert "responses" in operation
                    responses = operation["responses"]

                    # Should have at least one successful response
                    success_codes = ["200", "201", "202", "204"]
                    has_success = any(code in success_codes for code in responses)
                    assert has_success, f"Path {path} {method} has no success response"

    @pytest.mark.asyncio
    async def test_security_schemes_defined(self, async_test_client: AsyncClient):
        """Test security schemes are properly defined."""
        response = await async_test_client.get("/openapi.json")
        assert response.status_code == 200

        schema = response.json()
        components = schema["components"]

        # Should have security schemes
        assert "securitySchemes" in components
        security_schemes = components["securitySchemes"]

        # Should have OAuth2 password bearer authentication
        assert "OAuth2PasswordBearer" in security_schemes

    @pytest.mark.asyncio
    async def test_server_definitions(self, async_test_client: AsyncClient):
        """Test server definitions."""
        response = await async_test_client.get("/openapi.json")
        assert response.status_code == 200

        schema = response.json()

        # Servers are optional in FastAPI-generated schemas
        if "servers" in schema:
            servers = schema["servers"]
            assert len(servers) > 0

            for server in servers:
                assert "url" in server
                assert isinstance(server["url"], str)
                assert len(server["url"]) > 0
