from __future__ import annotations

from typing import Any, TypeVar

import httpx
from pydantic import BaseModel

from brazekit.errors import BrazeAPIError, BrazeRateLimitError
from brazekit.rate_limit import RateLimitInfo, RateLimiter
from brazekit.retry import RetryPolicy

__all__ = ["BaseEndpoint", "AsyncBaseEndpoint"]

T = TypeVar("T", bound=BaseModel)


class BaseEndpoint:
    """Shared logic for sync endpoint groups."""

    def __init__(
        self,
        client: httpx.Client,
        base_url: str,
        rate_limiter: RateLimiter,
        retry_policy: RetryPolicy,
    ) -> None:
        self._client = client
        self._base_url = base_url
        self._rate_limiter = rate_limiter
        self._retry_policy = retry_policy

    def _url(self, path: str) -> str:
        return f"{self._base_url}{path}"

    def _post(
        self,
        path: str,
        body: dict[str, Any],
        response_model: type[T],
    ) -> T:
        """POST with retry, rate-limiting, and response parsing."""
        self._rate_limiter.wait_if_needed()

        request = self._client.build_request("POST", self._url(path), json=body)
        response = self._retry_policy.execute(self._client, request)

        # Update rate limiter from response headers
        self._rate_limiter.update(RateLimitInfo.from_headers(response.headers))

        return _parse_response(response, response_model)

    def _get(
        self,
        path: str,
        params: dict[str, Any] | None = None,
        response_model: type[T] | None = None,
    ) -> T | dict[str, Any]:
        """GET with retry, rate-limiting, and optional response parsing."""
        self._rate_limiter.wait_if_needed()

        request = self._client.build_request("GET", self._url(path), params=params)
        response = self._retry_policy.execute(self._client, request)

        self._rate_limiter.update(RateLimitInfo.from_headers(response.headers))

        if response_model is not None:
            return _parse_response(response, response_model)

        _check_status(response)
        return response.json()  # type: ignore[no-any-return]


class AsyncBaseEndpoint:
    """Shared logic for async endpoint groups."""

    def __init__(
        self,
        client: httpx.AsyncClient,
        base_url: str,
        rate_limiter: RateLimiter,
        retry_policy: RetryPolicy,
    ) -> None:
        self._client = client
        self._base_url = base_url
        self._rate_limiter = rate_limiter
        self._retry_policy = retry_policy

    def _url(self, path: str) -> str:
        return f"{self._base_url}{path}"

    async def _post(
        self,
        path: str,
        body: dict[str, Any],
        response_model: type[T],
    ) -> T:
        """POST with retry, rate-limiting, and response parsing."""
        await self._rate_limiter.async_wait_if_needed()

        request = self._client.build_request("POST", self._url(path), json=body)
        response = await self._retry_policy.async_execute(self._client, request)

        self._rate_limiter.update(RateLimitInfo.from_headers(response.headers))

        return _parse_response(response, response_model)

    async def _get(
        self,
        path: str,
        params: dict[str, Any] | None = None,
        response_model: type[T] | None = None,
    ) -> T | dict[str, Any]:
        """GET with retry, rate-limiting, and optional response parsing."""
        await self._rate_limiter.async_wait_if_needed()

        request = self._client.build_request("GET", self._url(path), params=params)
        response = await self._retry_policy.async_execute(self._client, request)

        self._rate_limiter.update(RateLimitInfo.from_headers(response.headers))

        if response_model is not None:
            return _parse_response(response, response_model)

        _check_status(response)
        return response.json()  # type: ignore[no-any-return]


def _check_status(response: httpx.Response) -> None:
    """Raise on non-2xx status codes."""
    if response.status_code >= 400:
        try:
            body = response.json()
        except Exception:
            body = {}
        message = body.get("message", response.reason_phrase or "Unknown error")
        if response.status_code == 429:
            raise BrazeRateLimitError(message=message, response_body=body)
        raise BrazeAPIError(
            message=message,
            status_code=response.status_code,
            response_body=body,
        )


def _parse_response(response: httpx.Response, model: type[T]) -> T:
    """Parse an HTTP response into a Pydantic model, raising on errors."""
    _check_status(response)
    return model.model_validate(response.json())
