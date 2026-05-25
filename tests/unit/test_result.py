"""Unit tests for the Result pattern."""

import pytest

from src.app.interfaces.result import Failure, Result, Success


def test_success_holds_data() -> None:
    r = Result.success(42)
    assert r.is_success()
    assert not r.is_failure()
    assert r.get_data() == 42
    assert r.get_error() is None


def test_failure_holds_error() -> None:
    r: Result[int] = Result.failure("boom")
    assert r.is_failure()
    assert r.get_error() == "boom"


def test_get_data_on_failure_raises() -> None:
    with pytest.raises(ValueError):
        Result.failure("boom").get_data()


def test_propagate_preserves_error() -> None:
    failed: Result[int] = Result.failure("bad input")
    propagated = failed.propagate()
    assert propagated.is_failure()
    assert propagated.get_error() == "bad input"


def test_propagate_defaults_when_no_error() -> None:
    # A failure constructed without a message still propagates a string.
    r: Result[int] = Result(_success=False)
    assert r.propagate().get_error() == "Operation failed"


def test_map_applies_on_success() -> None:
    r = Result.success(3).map(lambda x: x * 2)
    assert r.get_data() == 6


def test_map_catches_exception() -> None:
    def boom(_: int) -> int:
        raise RuntimeError("nope")

    r = Result.success(3).map(boom)
    assert r.is_failure()
    assert "nope" in (r.get_error() or "")


def test_map_skips_on_failure() -> None:
    r: Result[int] = Result.failure("err").map(lambda x: x * 2)
    assert r.is_failure()
    assert r.get_error() == "err"


def test_flat_map_chains() -> None:
    r = Result.success(3).flat_map(lambda x: Result.success(x + 1))
    assert r.get_data() == 4


def test_flat_map_propagates_failure() -> None:
    r: Result[int] = Result.failure("err").flat_map(lambda x: Result.success(x))
    assert r.is_failure()


def test_or_else_returns_default_on_failure() -> None:
    assert Result.failure("e").or_else(99) == 99
    assert Result.success(1).or_else(99) == 1


def test_or_else_get_computes_default() -> None:
    assert Result.failure("e").or_else_get(lambda: 7) == 7


def test_or_raise() -> None:
    assert Result.success(5).or_raise() == 5
    with pytest.raises(KeyError):
        Result.failure("e").or_raise(KeyError)


def test_success_and_failure_aliases() -> None:
    assert Success("ok").get_data() == "ok"
    assert Failure("bad").is_failure()
