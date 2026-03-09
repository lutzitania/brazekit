"""Tests for brazekit.errors — error hierarchy and formatting."""

from __future__ import annotations

import pytest

from brazekit.errors import (
    BrazeAPIError,
    BrazeError,
    BrazeRateLimitError,
    BrazeValidationError,
)


class TestErrorHierarchy:
    """Test that error classes inherit correctly."""

    def test_braze_error_is_exception(self) -> None:
        assert issubclass(BrazeError, Exception)

    def test_api_error_is_braze_error(self) -> None:
        assert issubclass(BrazeAPIError, BrazeError)

    def test_rate_limit_error_is_api_error(self) -> None:
        assert issubclass(BrazeRateLimitError, BrazeAPIError)

    def test_validation_error_is_braze_error(self) -> None:
        assert issubclass(BrazeValidationError, BrazeError)

    def test_can_catch_api_error_as_braze_error(self) -> None:
        with pytest.raises(BrazeError):
            raise BrazeAPIError("fail", status_code=400)

    def test_can_catch_rate_limit_as_api_error(self) -> None:
        with pytest.raises(BrazeAPIError):
            raise BrazeRateLimitError()


class TestBrazeAPIError:
    """Tests for BrazeAPIError."""

    def test_attributes(self) -> None:
        err = BrazeAPIError(
            message="Bad request",
            status_code=400,
            response_body={"message": "Bad request"},
            errors=["field invalid"],
        )
        assert err.status_code == 400
        assert err.response_body == {"message": "Bad request"}
        assert err.errors == ["field invalid"]

    def test_str_format(self) -> None:
        err = BrazeAPIError("Not found", status_code=404)
        result = str(err)
        assert "[404]" in result
        assert "Not found" in result

    def test_str_with_errors(self) -> None:
        err = BrazeAPIError("Bad", status_code=400, errors=["err1", "err2"])
        result = str(err)
        assert "errors=" in result
        assert "err1" in result

    def test_str_without_errors(self) -> None:
        err = BrazeAPIError("Server error", status_code=500)
        result = str(err)
        assert "errors=" not in result

    def test_default_response_body(self) -> None:
        err = BrazeAPIError("fail", status_code=500)
        assert err.response_body == {}

    def test_default_errors(self) -> None:
        err = BrazeAPIError("fail", status_code=500)
        assert err.errors == []


class TestBrazeRateLimitError:
    """Tests for BrazeRateLimitError."""

    def test_default_message(self) -> None:
        err = BrazeRateLimitError()
        assert "Rate limit exceeded" in str(err)

    def test_status_code_is_429(self) -> None:
        err = BrazeRateLimitError()
        assert err.status_code == 429

    def test_retry_after(self) -> None:
        err = BrazeRateLimitError(retry_after=30.0)
        assert err.retry_after == 30.0

    def test_retry_after_none(self) -> None:
        err = BrazeRateLimitError()
        assert err.retry_after is None

    def test_custom_message(self) -> None:
        err = BrazeRateLimitError(message="Too many requests")
        assert "Too many requests" in str(err)

    def test_with_response_body(self) -> None:
        body = {"message": "Rate limit exceeded", "errors": []}
        err = BrazeRateLimitError(response_body=body)
        assert err.response_body == body


class TestBrazeValidationError:
    """Tests for BrazeValidationError."""

    def test_is_braze_error(self) -> None:
        err = BrazeValidationError("invalid input")
        assert isinstance(err, BrazeError)
        assert str(err) == "invalid input"
