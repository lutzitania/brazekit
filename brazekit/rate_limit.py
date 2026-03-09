from __future__ import annotations

import threading
import time

import httpx

__all__ = ["RateLimiter", "RateLimitInfo"]


class RateLimitInfo:
    """Parsed rate-limit state from Braze response headers."""

    def __init__(
        self,
        limit: int | None = None,
        remaining: int | None = None,
        reset_at: float | None = None,
    ) -> None:
        self.limit = limit
        self.remaining = remaining
        self.reset_at = reset_at

    @classmethod
    def from_headers(cls, headers: httpx.Headers) -> RateLimitInfo:
        """Parse X-RateLimit-* headers from a Braze response."""
        limit = _safe_int(headers.get("X-RateLimit-Limit"))
        remaining = _safe_int(headers.get("X-RateLimit-Remaining"))
        reset_raw = headers.get("X-RateLimit-Reset")
        reset_at: float | None = None
        if reset_raw is not None:
            try:
                reset_at = float(reset_raw)
            except ValueError:
                pass
        return cls(limit=limit, remaining=remaining, reset_at=reset_at)

    @property
    def seconds_until_reset(self) -> float:
        """Seconds remaining until the rate-limit window resets."""
        if self.reset_at is None:
            return 0.0
        return max(0.0, self.reset_at - time.time())


def _safe_int(value: str | None) -> int | None:
    if value is None:
        return None
    try:
        return int(value)
    except ValueError:
        return None


class RateLimiter:
    """Token-bucket rate limiter that respects Braze response headers.

    Thread-safe. Call ``update`` after every response, and ``wait_if_needed``
    before every request.
    """

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._remaining: int | None = None
        self._reset_at: float | None = None

    def update(self, info: RateLimitInfo) -> None:
        """Update internal state from a response's rate-limit headers."""
        with self._lock:
            if info.remaining is not None:
                self._remaining = info.remaining
            if info.reset_at is not None:
                self._reset_at = info.reset_at

    def wait_if_needed(self) -> float:
        """Block until a request can safely be sent. Returns seconds waited."""
        with self._lock:
            if self._remaining is not None and self._remaining <= 0 and self._reset_at is not None:
                wait_seconds = max(0.0, self._reset_at - time.time())
            else:
                return 0.0

        if wait_seconds > 0:
            time.sleep(wait_seconds)
        return wait_seconds

    async def async_wait_if_needed(self) -> float:
        """Async version of wait_if_needed."""
        import asyncio

        with self._lock:
            if self._remaining is not None and self._remaining <= 0 and self._reset_at is not None:
                wait_seconds = max(0.0, self._reset_at - time.time())
            else:
                return 0.0

        if wait_seconds > 0:
            await asyncio.sleep(wait_seconds)
        return wait_seconds
