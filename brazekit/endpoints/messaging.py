from __future__ import annotations

from typing import Any

from brazekit.endpoints.base import AsyncBaseEndpoint, BaseEndpoint
from brazekit.models.common import BrazeResponse
from brazekit.models.messaging import (
    CampaignTriggerSendRequest,
    CanvasTriggerSendRequest,
    MessageSendRequest,
    MessageSendResponse,
    Messages,
    Recipient,
)

__all__ = ["MessagingEndpoint", "AsyncMessagingEndpoint"]


class MessagingEndpoint(BaseEndpoint):
    """Sync endpoints for messaging operations."""

    def send(
        self,
        messages: Messages,
        external_user_ids: list[str] | None = None,
        segment_id: str | None = None,
        broadcast: bool = False,
    ) -> MessageSendResponse:
        """POST /messages/send — send a transactional message."""
        req = MessageSendRequest(
            external_user_ids=external_user_ids or [],
            segment_id=segment_id,
            messages=messages,
            broadcast=broadcast,
        )
        return self._post(
            "/messages/send",
            req.model_dump(exclude_none=True, by_alias=True),
            MessageSendResponse,
        )

    def trigger_campaign(
        self,
        campaign_id: str,
        recipients: list[Recipient] | None = None,
        broadcast: bool = False,
        trigger_properties: dict[str, Any] | None = None,
    ) -> BrazeResponse:
        """POST /campaigns/trigger/send — trigger an API campaign."""
        req = CampaignTriggerSendRequest(
            campaign_id=campaign_id,
            recipients=recipients or [],
            broadcast=broadcast,
            trigger_properties=trigger_properties or {},
        )
        return self._post(
            "/campaigns/trigger/send",
            req.model_dump(exclude_none=True),
            BrazeResponse,
        )

    def trigger_canvas(
        self,
        canvas_id: str,
        recipients: list[Recipient] | None = None,
        broadcast: bool = False,
        trigger_properties: dict[str, Any] | None = None,
        canvas_entry_properties: dict[str, Any] | None = None,
    ) -> BrazeResponse:
        """POST /canvas/trigger/send — trigger a Canvas via the API."""
        req = CanvasTriggerSendRequest(
            canvas_id=canvas_id,
            recipients=recipients or [],
            broadcast=broadcast,
            trigger_properties=trigger_properties or {},
            canvas_entry_properties=canvas_entry_properties or {},
        )
        return self._post(
            "/canvas/trigger/send",
            req.model_dump(exclude_none=True),
            BrazeResponse,
        )


class AsyncMessagingEndpoint(AsyncBaseEndpoint):
    """Async endpoints for messaging operations."""

    async def send(
        self,
        messages: Messages,
        external_user_ids: list[str] | None = None,
        segment_id: str | None = None,
        broadcast: bool = False,
    ) -> MessageSendResponse:
        """POST /messages/send — send a transactional message."""
        req = MessageSendRequest(
            external_user_ids=external_user_ids or [],
            segment_id=segment_id,
            messages=messages,
            broadcast=broadcast,
        )
        return await self._post(
            "/messages/send",
            req.model_dump(exclude_none=True, by_alias=True),
            MessageSendResponse,
        )

    async def trigger_campaign(
        self,
        campaign_id: str,
        recipients: list[Recipient] | None = None,
        broadcast: bool = False,
        trigger_properties: dict[str, Any] | None = None,
    ) -> BrazeResponse:
        """POST /campaigns/trigger/send — trigger an API campaign."""
        req = CampaignTriggerSendRequest(
            campaign_id=campaign_id,
            recipients=recipients or [],
            broadcast=broadcast,
            trigger_properties=trigger_properties or {},
        )
        return await self._post(
            "/campaigns/trigger/send",
            req.model_dump(exclude_none=True),
            BrazeResponse,
        )

    async def trigger_canvas(
        self,
        canvas_id: str,
        recipients: list[Recipient] | None = None,
        broadcast: bool = False,
        trigger_properties: dict[str, Any] | None = None,
        canvas_entry_properties: dict[str, Any] | None = None,
    ) -> BrazeResponse:
        """POST /canvas/trigger/send — trigger a Canvas via the API."""
        req = CanvasTriggerSendRequest(
            canvas_id=canvas_id,
            recipients=recipients or [],
            broadcast=broadcast,
            trigger_properties=trigger_properties or {},
            canvas_entry_properties=canvas_entry_properties or {},
        )
        return await self._post(
            "/canvas/trigger/send",
            req.model_dump(exclude_none=True),
            BrazeResponse,
        )
