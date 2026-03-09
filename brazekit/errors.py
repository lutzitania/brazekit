from __future__ import annotations

__all__ = [
    "BrazeError",
    "BrazeAPIError",
    "BrazeRateLimitError",
    "BrazeValidationError",
]


class BrazeError(Exception):
    """Base exception for all brazekit errors."""


class BrazeAPIError(BrazeError):
    """HTTP error returned by the Braze API."""

    def __init__(
        self,
        message: str,
        status_code: int,
        response_body: dict | None = None,
        errors: list[str] | None = None,
    ) -> None:
        self.status_code = status_code
        self.response_body = response_body or {}
        self.errors = errors or []
        super().__init__(message)

    def __str__(self) -> str:
        parts = [f"[{self.status_code}] {super().__str__()}"]
        if self.errors:
            parts.append(f" errors={self.errors}")
        return "".join(parts)


class BrazeRateLimitError(BrazeAPIError):
    """429 rate-limit error from the Braze API."""

    def __init__(
        self,
        message: str = "Rate limit exceeded",
        response_body: dict | None = None,
        retry_after: float | None = None,
    ) -> None:
        self.retry_after = retry_after
        super().__init__(message=message, status_code=429, response_body=response_body)


class BrazeValidationError(BrazeError):
    """Local validation failure before sending a request."""
