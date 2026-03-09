from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from brazekit.endpoints.base import AsyncBaseEndpoint, BaseEndpoint
from brazekit.models.common import BrazeResponse

__all__ = [
    "SubscriptionsEndpoint",
    "AsyncSubscriptionsEndpoint",
    "SubscriptionStatusResponse",
]


class SubscriptionStatusResponse(BaseModel):
    """Response from GET /subscription/status/get."""

    message: str = ""
    status: list[dict[str, Any]] = Field(default_factory=list)

    model_config = {"populate_by_name": True, "extra": "allow"}

    @property
    def ok(self) -> bool:
        return self.message == "success"


class SubscriptionsEndpoint(BaseEndpoint):
    """Sync endpoints for subscription group management."""

    def set_status(
        self,
        subscription_group_id: str,
        subscription_state: str,
        external_ids: list[str] | None = None,
        emails: list[str] | None = None,
        phones: list[str] | None = None,
    ) -> BrazeResponse:
        """POST /subscription/status/set — update subscription group status."""
        body: dict[str, Any] = {
            "subscription_group_id": subscription_group_id,
            "subscription_state": subscription_state,
        }
        if external_ids:
            body["external_id"] = external_ids
        if emails:
            body["email"] = emails
        if phones:
            body["phone"] = phones
        return self._post("/subscription/status/set", body, BrazeResponse)

    def get_status(
        self,
        subscription_group_id: str,
        external_ids: list[str] | None = None,
        emails: list[str] | None = None,
        phones: list[str] | None = None,
    ) -> SubscriptionStatusResponse:
        """GET /subscription/status/get — query subscription group status."""
        params: dict[str, Any] = {"subscription_group_id": subscription_group_id}
        if external_ids:
            params["external_id"] = external_ids
        if emails:
            params["email"] = emails
        if phones:
            params["phone"] = phones
        return self._get(  # type: ignore[return-value]
            "/subscription/status/get",
            params=params,
            response_model=SubscriptionStatusResponse,
        )


class AsyncSubscriptionsEndpoint(AsyncBaseEndpoint):
    """Async endpoints for subscription group management."""

    async def set_status(
        self,
        subscription_group_id: str,
        subscription_state: str,
        external_ids: list[str] | None = None,
        emails: list[str] | None = None,
        phones: list[str] | None = None,
    ) -> BrazeResponse:
        """POST /subscription/status/set — update subscription group status."""
        body: dict[str, Any] = {
            "subscription_group_id": subscription_group_id,
            "subscription_state": subscription_state,
        }
        if external_ids:
            body["external_id"] = external_ids
        if emails:
            body["email"] = emails
        if phones:
            body["phone"] = phones
        return await self._post("/subscription/status/set", body, BrazeResponse)

    async def get_status(
        self,
        subscription_group_id: str,
        external_ids: list[str] | None = None,
        emails: list[str] | None = None,
        phones: list[str] | None = None,
    ) -> SubscriptionStatusResponse:
        """GET /subscription/status/get — query subscription group status."""
        params: dict[str, Any] = {"subscription_group_id": subscription_group_id}
        if external_ids:
            params["external_id"] = external_ids
        if emails:
            params["email"] = emails
        if phones:
            params["phone"] = phones
        return await self._get(  # type: ignore[return-value]
            "/subscription/status/get",
            params=params,
            response_model=SubscriptionStatusResponse,
        )
