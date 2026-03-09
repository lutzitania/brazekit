from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from brazekit.models.common import UserAlias

__all__ = [
    "MessageSendRequest",
    "MessageSendResponse",
    "CampaignTriggerSendRequest",
    "CanvasTriggerSendRequest",
    "ApplePush",
    "AndroidPush",
    "EmailMessage",
    "WebhookMessage",
    "ContentCard",
]


# -- Message content types --


class ApplePush(BaseModel):
    """Apple push notification content."""

    alert: str | dict[str, Any] | None = None
    badge: int | None = None
    sound: str | None = None
    extra: dict[str, Any] = Field(default_factory=dict)

    model_config = {"populate_by_name": True, "extra": "allow"}


class AndroidPush(BaseModel):
    """Android push notification content."""

    alert: str | None = None
    title: str | None = None
    extra: dict[str, Any] = Field(default_factory=dict)

    model_config = {"populate_by_name": True, "extra": "allow"}


class EmailMessage(BaseModel):
    """Email message content."""

    app_id: str | None = None
    subject: str | None = None
    from_: str | None = Field(default=None, alias="from")
    reply_to: str | None = None
    body: str | None = None
    plaintext_body: str | None = None
    preheader: str | None = None
    email_template_id: str | None = None

    model_config = {"populate_by_name": True, "extra": "allow"}


class WebhookMessage(BaseModel):
    """Webhook message content."""

    url: str
    method: str = "POST"
    body: str | None = None
    headers: dict[str, str] = Field(default_factory=dict)
    content_type: str = "application/json"

    model_config = {"populate_by_name": True, "extra": "allow"}


class ContentCard(BaseModel):
    """Content card message content."""

    title: str | None = None
    description: str | None = None
    image_url: str | None = None
    url: str | None = None
    extras: dict[str, Any] = Field(default_factory=dict)

    model_config = {"populate_by_name": True, "extra": "allow"}


class Messages(BaseModel):
    """Container for message content across channels."""

    apple_push: ApplePush | None = None
    android_push: AndroidPush | None = None
    email: EmailMessage | None = None
    webhook: WebhookMessage | None = None
    content_card: ContentCard | None = None

    model_config = {"populate_by_name": True, "extra": "allow"}


# -- Recipient --


class Recipient(BaseModel):
    """A single recipient for triggered sends."""

    external_user_id: str | None = None
    user_alias: UserAlias | None = None
    trigger_properties: dict[str, Any] = Field(default_factory=dict)

    model_config = {"populate_by_name": True}


# -- Request / Response models --


class MessageSendRequest(BaseModel):
    """Request body for POST /messages/send."""

    external_user_ids: list[str] = Field(default_factory=list)
    user_aliases: list[UserAlias] = Field(default_factory=list)
    segment_id: str | None = None
    messages: Messages = Field(default_factory=Messages)
    broadcast: bool = False

    model_config = {"populate_by_name": True}


class MessageSendResponse(BaseModel):
    """Response from POST /messages/send."""

    message: str = ""
    dispatch_id: str | None = None
    errors: list[dict[str, Any]] = Field(default_factory=list)

    model_config = {"populate_by_name": True, "extra": "allow"}

    @property
    def ok(self) -> bool:
        return self.message == "success"


class CampaignTriggerSendRequest(BaseModel):
    """Request body for POST /campaigns/trigger/send."""

    campaign_id: str
    recipients: list[Recipient] = Field(default_factory=list)
    broadcast: bool = False
    trigger_properties: dict[str, Any] = Field(default_factory=dict)

    model_config = {"populate_by_name": True}


class CanvasTriggerSendRequest(BaseModel):
    """Request body for POST /canvas/trigger/send."""

    canvas_id: str
    recipients: list[Recipient] = Field(default_factory=list)
    broadcast: bool = False
    trigger_properties: dict[str, Any] = Field(default_factory=dict)
    canvas_entry_properties: dict[str, Any] = Field(default_factory=dict)

    model_config = {"populate_by_name": True}
