"""Shared fixtures for brazekit tests."""

from __future__ import annotations

import json
from typing import Any, Callable

import httpx
import pytest

from brazekit.config import BrazeConfig, Instance
from brazekit.client import BrazeClient
from brazekit.rate_limit import RateLimiter
from brazekit.retry import RetryPolicy


@pytest.fixture
def braze_config() -> BrazeConfig:
    """A BrazeConfig pointing at a fake base URL."""
    return BrazeConfig(
        api_key="test-api-key-123",
        base_url="https://rest.fake.braze.com",
    )


@pytest.fixture
def braze_config_with_instance() -> BrazeConfig:
    """A BrazeConfig using an Instance enum."""
    return BrazeConfig(
        api_key="test-api-key-456",
        instance=Instance.US_01,
    )


def make_mock_transport(
    responses: dict[str, Any] | None = None,
    status_code: int = 200,
    handler: Callable[[httpx.Request], httpx.Response] | None = None,
    headers: dict[str, str] | None = None,
) -> httpx.MockTransport:
    """Create a MockTransport that returns a configurable JSON response.

    Parameters
    ----------
    responses : dict | None
        A JSON-serializable dict to return as the response body.
        If a handler is provided, this is ignored.
    status_code : int
        HTTP status code to return (default 200).
    handler : callable | None
        Custom handler ``(request) -> Response``. Takes priority.
    headers : dict | None
        Extra response headers.
    """
    default_headers = {
        "Content-Type": "application/json",
        "X-RateLimit-Limit": "250000",
        "X-RateLimit-Remaining": "249999",
        "X-RateLimit-Reset": "1700000000",
    }
    if headers:
        default_headers.update(headers)

    if handler is not None:
        return httpx.MockTransport(handler)

    body = responses if responses is not None else {"message": "success"}

    def _handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            status_code=status_code,
            json=body,
            headers=default_headers,
        )

    return httpx.MockTransport(_handler)


@pytest.fixture
def mock_transport() -> httpx.MockTransport:
    """A default mock transport returning ``{"message": "success"}``."""
    return make_mock_transport()


@pytest.fixture
def braze_client(braze_config: BrazeConfig) -> BrazeClient:
    """A BrazeClient with a mock transport returning success responses."""
    transport = make_mock_transport(
        responses={
            "message": "success",
            "attributes_processed": 1,
            "events_processed": 0,
            "purchases_processed": 0,
        }
    )
    client = BrazeClient(braze_config)
    # Replace the internal httpx.Client with one using mock transport
    client._http.close()
    client._http = httpx.Client(
        headers={
            "Authorization": f"Bearer {braze_config.api_key}",
            "Content-Type": "application/json",
        },
        timeout=braze_config.timeout,
        transport=transport,
    )
    return client


@pytest.fixture
def rate_limiter() -> RateLimiter:
    """A fresh RateLimiter instance."""
    return RateLimiter()


@pytest.fixture
def retry_policy() -> RetryPolicy:
    """A RetryPolicy with no retries (for fast tests)."""
    return RetryPolicy(max_retries=0)
