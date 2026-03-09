from __future__ import annotations

import time
from dataclasses import dataclass, field

import httpx

from brazekit.errors import BrazeAPIError, BrazeRateLimitError

__all__ = ["RetryPolicy"]

_DEFAULT_RETRYABLE_STATUS_CODES = frozenset({429, 500, 502, 503, 504})


@dataclass
class RetryPolicy:
    """Configurable retry with exponential backoff."""

    max_retries: int = 3
    backoff_factor: float = 0.5
    retryable_status_codes: frozenset[int] = field(
        default_factory=lambda: _DEFAULT_RETRYABLE_STATUS_CODES
    )

    def _delay_for_attempt(self, attempt: int) -> float:
        return self.backoff_factor * (2 ** attempt)

    def execute(
        self,
        client: httpx.Client,
        request: httpx.Request,
    ) -> httpx.Response:
        """Send the request, retrying on transient failures."""
        last_exception: Exception | None = None

        for attempt in range(self.max_retries + 1):
            try:
                response = client.send(request)
            except httpx.TransportError as exc:
                last_exception = exc
                if attempt < self.max_retries:
                    time.sleep(self._delay_for_attempt(attempt))
                    continue
                raise

            if response.status_code not in self.retryable_status_codes:
                return response

            # Retryable status
            if response.status_code == 429:
                retry_after = response.headers.get("Retry-After")
                delay = float(retry_after) if retry_after else self._delay_for_attempt(attempt)
            else:
                delay = self._delay_for_attempt(attempt)

            if attempt < self.max_retries:
                time.sleep(delay)
                last_exception = _error_from_response(response)
                continue

            # Last attempt exhausted — raise
            raise _error_from_response(response)

        # Should not reach here, but satisfy the type checker
        assert last_exception is not None
        raise last_exception

    async def async_execute(
        self,
        client: httpx.AsyncClient,
        request: httpx.Request,
    ) -> httpx.Response:
        """Async version of execute."""
        import asyncio

        last_exception: Exception | None = None

        for attempt in range(self.max_retries + 1):
            try:
                response = await client.send(request)
            except httpx.TransportError as exc:
                last_exception = exc
                if attempt < self.max_retries:
                    await asyncio.sleep(self._delay_for_attempt(attempt))
                    continue
                raise

            if response.status_code not in self.retryable_status_codes:
                return response

            if response.status_code == 429:
                retry_after = response.headers.get("Retry-After")
                delay = float(retry_after) if retry_after else self._delay_for_attempt(attempt)
            else:
                delay = self._delay_for_attempt(attempt)

            if attempt < self.max_retries:
                await asyncio.sleep(delay)
                last_exception = _error_from_response(response)
                continue

            raise _error_from_response(response)

        assert last_exception is not None
        raise last_exception


def _error_from_response(response: httpx.Response) -> BrazeAPIError:
    """Build the appropriate error from an HTTP response."""
    try:
        body = response.json()
    except Exception:
        body = {}

    message = body.get("message", response.reason_phrase or "Unknown error")
    errors = body.get("errors", [])

    if response.status_code == 429:
        retry_after_raw = response.headers.get("Retry-After")
        retry_after = float(retry_after_raw) if retry_after_raw else None
        return BrazeRateLimitError(
            message=message,
            response_body=body,
            retry_after=retry_after,
        )

    return BrazeAPIError(
        message=message,
        status_code=response.status_code,
        response_body=body,
        errors=[str(e) for e in errors] if errors else [],
    )
