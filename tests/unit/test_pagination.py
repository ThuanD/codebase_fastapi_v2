"""Unit tests for pagination helpers."""

from src.app.services.pagination import PaginatedResponse, PaginationParams


def test_offset_and_limit() -> None:
    params = PaginationParams(page=3, size=20)
    assert params.offset == 40
    assert params.limit == 20


def test_first_page_offset_is_zero() -> None:
    assert PaginationParams(page=1, size=10).offset == 0


def test_paginated_response_create_rounds_up_pages() -> None:
    params = PaginationParams(page=1, size=10)
    resp = PaginatedResponse.create(items=[1, 2, 3], total=23, params=params)
    assert resp.total == 23
    assert resp.pages == 3  # ceil(23 / 10)
    assert resp.page == 1
    assert resp.size == 10
    assert resp.items == [1, 2, 3]


def test_paginated_response_exact_division() -> None:
    params = PaginationParams(page=2, size=5)
    resp = PaginatedResponse.create(items=[], total=10, params=params)
    assert resp.pages == 2
