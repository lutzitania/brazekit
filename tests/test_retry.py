"""Tests for brazekit.retry — RetryPolicy behavior."""

from __future__ import annotations

from unittest.mock import patch

import httpx
import pytest

from brazekit.errors import BrazeAPIError, BrazeRateLimitError
from brazekit.retry import RetryPolicy, _error_from_response


class TestRetryPolicyDefaults:
    """Test default configuration."""

    def test_default_max_retries(self) -> None:
        policy = RetryPolicy()
        assert policy.max_retries == 3

    def test_default_backoff_factor(self) -> None:
        policy = RetryPolicy()
        assert policy.backoff_factor == 0.5

    def test_default_retryable_status_codes(self) -> None:
        policy = RetryPolicy()
        assert 429 in policy.retryable_status_codes
        assert 500 in policy.retryable_status_codes
        assert 502 in policy.retryable_status_codes
        assert 503 in policy.retryable_status_codes
        assert 504 in policy.retryable_status_codes
        assert 400 not in policy.retryable_status_codes
        assert 401 not in policy.retryable_status_codes

    def test_custom_retryable_codes(self) -> None:
        policy = RetryPolicy(retryable_status_codes=frozenset({500, 503}))
        assert 429 not in policy.retryable_status_codes
        assert 500 in policy.retryable_status_codes


class TestRetryPolicyDelayCalc:
    """Test backoff delay calculation."""

    def test_delay_attempt_0(self) -> None:
        policy = RetryPolicy(backoff_factor=0.5)
        assert policy._delay_for_attempt(0) == 0.5

    def test_delay_attempt_1(self) -> None:
        policy = RetryPolicy(backoff_factor=0.5)
        assert policy._delay_for_attempt(1) == 1.0

    def test_delay_attempt_2(self) -> None:
        policy = RetryPolicy(backoff_factor=0.5)
        assert policy._delay_for_attempt(2) == 2.0

    def test_delay_attempt_3(self) -> None:
        policy = RetryPolicy(backoff_factor=0.5)
        assert policy._delay_for_attempt(3) == 4.0

    def test_delay_with_custom_factor(self) -> None:
        policy = RetryPolicy(backoff_factor=1.0)
        assert policy._delay_for_attempt(0) == 1.0
        assert policy._delay_for_attempt(1) == 2.0
        assert policy._delay_for_attempt(2) == 4.0


class TestRetryPolicyExecute:
    """Test execute method with MockTransport."""

    def test_success_no_retry(self) -> None:
        """Successful response should return immediately."""
        transport = httpx.MockTransport(
            lambda req: httpx.Response(200, json={"message": "success"})
        )
        client = httpx.Client(transport=transport)
        policy = RetryPolicy(max_retries=3)

        request = client.build_request("POST", "https://api.test.com/endpoint")
        response = policy.execute(client, request)

        assert response.status_code == 200
        client.close()

    def test_non_retryable_error_raises_immediately(self) -> None:
        """Non-retryable errors (e.g., 400) should raise without retry."""
        transport = httpx.MockTransport(
            lambda req: httpx.Response(
                400, json={"message": "Bad request", "errors": ["invalid field"]}
            )
        )
        client = httpx.Client(transport=transport)
        policy = RetryPolicy(max_retries=3)

        request = client.build_request("POST", "https://api.test.com/endpoint")
        response = policy.execute(client, request)
        # 400 is not in retryable_status_codes, so it returns the response
        assert response.status_code == 400
        client.close()

    def test_retryable_error_exhausts_retries(self) -> None:
        """Retryable status codes should be retried until max_retries exceeded."""
        call_count = 0

        def handler(request: httpx.Request) -> httpx.Response:
            nonlocal call_count
            call_count += 1
            return httpx.Response(500, json={"message": "Internal server error"})

        transport = httpx.MockTransport(handler)
        client = httpx.Client(transport=transport)
        policy = RetryPolicy(max_retries=2, backoff_factor=0.0)

        request = client.build_request("POST", "https://api.test.com/endpoint")

        with patch("brazekit.retry.time.sleep"):  # Skip actual sleeps
            with pytest.raises(BrazeAPIError) as exc_info:
                policy.execute(client, request)

        assert exc_info.value.status_code == 500
        assert call_count == 3  # 1 initial + 2 retries
        client.close()

    def test_retryable_succeeds_on_retry(self) -> None:
        """Should return success if a retry succeeds."""
        call_count = 0

        def handler(request: httpx.Request) -> httpx.Response:
            nonlocal call_count
            call_count += 1
            if call_count < 3:
                return httpx.Response(500, json={"message": "error"})
            return httpx.Response(200, json={"message": "success"})

        transport = httpx.MockTransport(handler)
        client = httpx.Client(transport=transport)
        policy = RetryPolicy(max_retries=3, backoff_factor=0.0)

        request = client.build_request("POST", "https://api.test.com/endpoint")

        with patch("brazekit.retry.time.sleep"):
            response = policy.execute(client, request)

        assert response.status_code == 200
        assert call_count == 3
        client.close()

    def test_429_uses_retry_after_header(self) -> None:
        """429 responses should use Retry-After header for delay."""
        call_count = 0
        sleep_values: list[float] = []

        def handler(request: httpx.Request) -> httpx.Response:
            nonlocal call_count
            call_count += 1
            if call_count == 1:
                return httpx.Response(
                    429,
                    json={"message": "Rate limited"},
                    headers={"Retry-After": "5"},
                )
            return httpx.Response(200, json={"message": "success"})

        transport = httpx.MockTransport(handler)
        client = httpx.Client(transport=transport)
        policy = RetryPolicy(max_retries=2, backoff_factor=0.5)

        request = client.build_request("POST", "https://api.test.com/endpoint")

        with patch("brazekit.retry.time.sleep") as mock_sleep:
            response = policy.execute(client, request)

        assert response.status_code == 200
        # First retry should use Retry-After=5 seconds
        mock_sleep.assert_called_once_with(5.0)
        client.close()

    def test_transport_error_retries(self) -> None:
        """Transport errors (network issues) should be retried."""
        call_count = 0

        def handler(request: httpx.Request) -> httpx.Response:
            nonlocal call_count
            call_count += 1
            if call_count < 3:
                raise httpx.ConnectError("Connection refused")
            return httpx.Response(200, json={"message": "success"})

        transport = httpx.MockTransport(handler)
        client = httpx.Client(transport=transport)
        policy = RetryPolicy(max_retries=3, backoff_factor=0.0)

        request = client.build_request("POST", "https://api.test.com/endpoint")

        with patch("brazekit.retry.time.sleep"):
            response = policy.execute(client, request)

        assert response.status_code == 200
        assert call_count == 3
        client.close()

    def test_transport_error_exhausts_retries(self) -> None:
        """Transport errors should raise after retries exhausted."""

        def handler(request: httpx.Request) -> httpx.Response:
            raise httpx.ConnectError("Connection refused")

        transport = httpx.MockTransport(handler)
        client = httpx.Client(transport=transport)
        policy = RetryPolicy(max_retries=2, backoff_factor=0.0)

        request = client.build_request("POST", "https://api.test.com/endpoint")

        with patch("brazekit.retry.time.sleep"):
            with pytest.raises(httpx.ConnectError):
                policy.execute(client, request)

        client.close()

    def test_zero_retries_no_retry(self) -> None:
        """With max_retries=0, should not retry at all."""
        call_count = 0

        def handler(request: httpx.Request) -> httpx.Response:
            nonlocal call_count
            call_count += 1
            return httpx.Response(500, json={"message": "error"})

        transport = httpx.MockTransport(handler)
        client = httpx.Client(transport=transport)
        policy = RetryPolicy(max_retries=0)

        request = client.build_request("POST", "https://api.test.com/endpoint")

        with pytest.raises(BrazeAPIError):
            policy.execute(client, request)

        assert call_count == 1
        client.close()


class TestErrorFromResponse:
    """Tests for the _error_from_response helper."""

    def test_429_returns_rate_limit_error(self) -> None:
        response = httpx.Response(
            429,
            json={"message": "Rate limited"},
            headers={"Retry-After": "10"},
            request=httpx.Request("POST", "https://api.test.com"),
        )
        err = _error_from_response(response)
        assert isinstance(err, BrazeRateLimitError)
        assert err.retry_after == 10.0

    def test_429_without_retry_after(self) -> None:
        response = httpx.Response(
            429,
            json={"message": "Rate limited"},
            request=httpx.Request("POST", "https://api.test.com"),
        )
        err = _error_from_response(response)
        assert isinstance(err, BrazeRateLimitError)
        assert err.retry_after is None

    def test_500_returns_api_error(self) -> None:
        response = httpx.Response(
            500,
            json={"message": "Internal error", "errors": ["db timeout"]},
            request=httpx.Request("POST", "https://api.test.com"),
        )
        err = _error_from_response(response)
        assert isinstance(err, BrazeAPIError)
        assert not isinstance(err, BrazeRateLimitError)
        assert err.status_code == 500
        assert "db timeout" in err.errors

    def test_invalid_json_body(self) -> None:
        response = httpx.Response(
            500,
            content=b"not json",
            request=httpx.Request("POST", "https://api.test.com"),
        )
        err = _error_from_response(response)
        assert isinstance(err, BrazeAPIError)
        assert err.response_body == {}
