"""Integration tests for user management endpoints (non-auth-gated routes)."""

from __future__ import annotations

from uuid import uuid4

import pytest
from httpx import AsyncClient

BASE = "/api/v1/users"


def _body(email: str = "newuser@example.com") -> dict[str, str]:
    return {
        "email": email,
        "password": "StrongPass1!",
        "first_name": "New",
        "last_name": "User",
    }


@pytest.mark.asyncio
async def test_create_user(async_test_client: AsyncClient) -> None:
    resp = await async_test_client.post(f"{BASE}/", json=_body())
    assert resp.status_code == 201
    assert resp.json()["email"] == "newuser@example.com"


@pytest.mark.asyncio
async def test_create_duplicate_user_fails(async_test_client: AsyncClient) -> None:
    body = _body("dup@example.com")
    assert (await async_test_client.post(f"{BASE}/", json=body)).status_code == 201
    resp = await async_test_client.post(f"{BASE}/", json=body)
    assert resp.status_code == 400


@pytest.mark.asyncio
async def test_get_user_by_id(async_test_client: AsyncClient) -> None:
    created = await async_test_client.post(f"{BASE}/", json=_body("getme@example.com"))
    user_id = created.json()["id"]
    resp = await async_test_client.get(f"{BASE}/{user_id}")
    assert resp.status_code == 200
    assert resp.json()["email"] == "getme@example.com"


@pytest.mark.asyncio
async def test_get_user_not_found(async_test_client: AsyncClient) -> None:
    resp = await async_test_client.get(f"{BASE}/{uuid4()}")
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_list_users(async_test_client: AsyncClient) -> None:
    await async_test_client.post(f"{BASE}/", json=_body("list1@example.com"))
    resp = await async_test_client.get(f"{BASE}/", params={"active_only": True})
    assert resp.status_code == 200
    body = resp.json()
    assert body["total"] >= 1
    assert isinstance(body["items"], list)


@pytest.mark.asyncio
async def test_search_users(async_test_client: AsyncClient) -> None:
    await async_test_client.post(f"{BASE}/", json=_body("searchable@example.com"))
    resp = await async_test_client.get(f"{BASE}/", params={"search": "searchable"})
    assert resp.status_code == 200
    assert resp.json()["total"] >= 1


@pytest.mark.asyncio
async def test_update_user(async_test_client: AsyncClient) -> None:
    created = await async_test_client.post(f"{BASE}/", json=_body("upd@example.com"))
    user_id = created.json()["id"]
    resp = await async_test_client.put(f"{BASE}/{user_id}", json={"first_name": "Renamed"})
    assert resp.status_code == 200
    assert resp.json()["first_name"] == "Renamed"


@pytest.mark.asyncio
async def test_update_user_not_found(async_test_client: AsyncClient) -> None:
    resp = await async_test_client.put(f"{BASE}/{uuid4()}", json={"first_name": "X"})
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_delete_user(async_test_client: AsyncClient) -> None:
    created = await async_test_client.post(f"{BASE}/", json=_body("del@example.com"))
    user_id = created.json()["id"]
    resp = await async_test_client.delete(f"{BASE}/{user_id}")
    assert resp.status_code == 204


@pytest.mark.asyncio
async def test_delete_user_not_found(async_test_client: AsyncClient) -> None:
    resp = await async_test_client.delete(f"{BASE}/{uuid4()}")
    assert resp.status_code == 404
