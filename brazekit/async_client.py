from __future__ import annotations

from functools import cached_property

import httpx

from brazekit.batch import AsyncBatchProcessor
from brazekit.config import BrazeConfig
from brazekit.endpoints.email import AsyncEmailEndpoint
from brazekit.endpoints.export import AsyncExportEndpoint
from brazekit.endpoints.messaging import AsyncMessagingEndpoint
from brazekit.endpoints.subscriptions import AsyncSubscriptionsEndpoint
from brazekit.endpoints.templates import AsyncTemplatesEndpoint
from brazekit.endpoints.user_data import AsyncUserDataEndpoint
from brazekit.rate_limit import RateLimiter
from brazekit.retry import RetryPolicy

__all__ = ["AsyncBrazeClient"]


class AsyncBrazeClient:
    """Asynchronous client for the Braze REST API.

    Usage::

        from brazekit import AsyncBrazeClient, BrazeConfig, Instance

        config = BrazeConfig(api_key="your-key", instance=Instance.US_01)
        async with AsyncBrazeClient(config) as client:
            response = await client.users.track(attributes=[...])
    """

    def __init__(self, config: BrazeConfig) -> None:
        self._config = config
        self._rate_limiter = RateLimiter()
        self._retry_policy = RetryPolicy(
            max_retries=config.max_retries,
            backoff_factor=config.backoff_factor,
        )
        self._http = httpx.AsyncClient(
            headers={
                "Authorization": f"Bearer {config.api_key}",
                "Content-Type": "application/json",
            },
            timeout=config.timeout,
        )

    def _make_endpoint_args(self) -> tuple:
        return (self._http, self._config.get_base_url(), self._rate_limiter, self._retry_policy)

    @cached_property
    def users(self) -> AsyncUserDataEndpoint:
        """User data endpoints (/users/track, /users/delete, etc.)."""
        return AsyncUserDataEndpoint(*self._make_endpoint_args())

    @cached_property
    def messaging(self) -> AsyncMessagingEndpoint:
        """Messaging endpoints (/messages/send, /campaigns/trigger/send, etc.)."""
        return AsyncMessagingEndpoint(*self._make_endpoint_args())

    @cached_property
    def export(self) -> AsyncExportEndpoint:
        """Export endpoints (/users/export/ids, /campaigns/list, etc.)."""
        return AsyncExportEndpoint(*self._make_endpoint_args())

    @cached_property
    def templates(self) -> AsyncTemplatesEndpoint:
        """Template endpoints (/templates/email/list, etc.)."""
        return AsyncTemplatesEndpoint(*self._make_endpoint_args())

    @cached_property
    def email(self) -> AsyncEmailEndpoint:
        """Email management endpoints (/email/status, /email/bounce/remove, etc.)."""
        return AsyncEmailEndpoint(*self._make_endpoint_args())

    @cached_property
    def subscriptions(self) -> AsyncSubscriptionsEndpoint:
        """Subscription endpoints (/subscription/status/set, etc.)."""
        return AsyncSubscriptionsEndpoint(*self._make_endpoint_args())

    def batch(self, max_batch_size: int = 75) -> AsyncBatchProcessor:
        """Create an AsyncBatchProcessor for bulk operations."""
        return AsyncBatchProcessor(self, max_batch_size=max_batch_size)

    async def close(self) -> None:
        """Close the underlying HTTP client."""
        await self._http.aclose()

    async def __aenter__(self) -> AsyncBrazeClient:
        return self

    async def __aexit__(self, *args: object) -> None:
        await self.close()
