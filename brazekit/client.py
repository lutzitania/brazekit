from __future__ import annotations

from functools import cached_property

import httpx

from brazekit.batch import BatchProcessor
from brazekit.config import BrazeConfig
from brazekit.endpoints.email import EmailEndpoint
from brazekit.endpoints.export import ExportEndpoint
from brazekit.endpoints.messaging import MessagingEndpoint
from brazekit.endpoints.subscriptions import SubscriptionsEndpoint
from brazekit.endpoints.templates import TemplatesEndpoint
from brazekit.endpoints.user_data import UserDataEndpoint
from brazekit.rate_limit import RateLimiter
from brazekit.retry import RetryPolicy

__all__ = ["BrazeClient"]


class BrazeClient:
    """Synchronous client for the Braze REST API.

    Usage::

        from brazekit import BrazeClient, BrazeConfig, Instance

        config = BrazeConfig(api_key="your-key", instance=Instance.US_01)
        client = BrazeClient(config)

        response = client.users.track(attributes=[...])
    """

    def __init__(self, config: BrazeConfig) -> None:
        self._config = config
        self._rate_limiter = RateLimiter()
        self._retry_policy = RetryPolicy(
            max_retries=config.max_retries,
            backoff_factor=config.backoff_factor,
        )
        self._http = httpx.Client(
            headers={
                "Authorization": f"Bearer {config.api_key}",
                "Content-Type": "application/json",
            },
            timeout=config.timeout,
        )

    def _make_endpoint_args(self) -> tuple:
        return (self._http, self._config.get_base_url(), self._rate_limiter, self._retry_policy)

    @cached_property
    def users(self) -> UserDataEndpoint:
        """User data endpoints (/users/track, /users/delete, etc.)."""
        return UserDataEndpoint(*self._make_endpoint_args())

    @cached_property
    def messaging(self) -> MessagingEndpoint:
        """Messaging endpoints (/messages/send, /campaigns/trigger/send, etc.)."""
        return MessagingEndpoint(*self._make_endpoint_args())

    @cached_property
    def export(self) -> ExportEndpoint:
        """Export endpoints (/users/export/ids, /campaigns/list, etc.)."""
        return ExportEndpoint(*self._make_endpoint_args())

    @cached_property
    def templates(self) -> TemplatesEndpoint:
        """Template endpoints (/templates/email/list, etc.)."""
        return TemplatesEndpoint(*self._make_endpoint_args())

    @cached_property
    def email(self) -> EmailEndpoint:
        """Email management endpoints (/email/status, /email/bounce/remove, etc.)."""
        return EmailEndpoint(*self._make_endpoint_args())

    @cached_property
    def subscriptions(self) -> SubscriptionsEndpoint:
        """Subscription endpoints (/subscription/status/set, etc.)."""
        return SubscriptionsEndpoint(*self._make_endpoint_args())

    def batch(self, max_batch_size: int = 75) -> BatchProcessor:
        """Create a BatchProcessor for bulk operations."""
        return BatchProcessor(self, max_batch_size=max_batch_size)

    def close(self) -> None:
        """Close the underlying HTTP client."""
        self._http.close()

    def __enter__(self) -> BrazeClient:
        return self

    def __exit__(self, *args: object) -> None:
        self.close()
