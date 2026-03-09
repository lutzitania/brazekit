from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field, model_validator

from brazekit.models.common import UserAlias

__all__ = [
    "UserAttributes",
    "Event",
    "Purchase",
    "UserTrackRequest",
    "UserTrackResponse",
    "UserDeleteRequest",
    "UserIdentifyRequest",
    "UserAliasRequest",
]


class UserAttributes(BaseModel):
    """Attributes payload for /users/track."""

    external_id: str | None = None
    braze_id: str | None = None
    user_alias: UserAlias | None = None

    # Standard profile fields
    email: str | None = None
    first_name: str | None = None
    last_name: str | None = None
    phone: str | None = None
    gender: str | None = None
    date_of_first_session: datetime | None = None
    date_of_last_session: datetime | None = None
    country: str | None = None
    city: str | None = None
    language: str | None = None
    time_zone: str | None = None
    email_subscribe: str | None = None
    push_subscribe: str | None = None

    # Catch-all for custom attributes
    custom_attributes: dict[str, Any] = Field(default_factory=dict)

    # Allow setting _update_existing_only
    _update_existing_only: bool | None = None

    model_config = {"populate_by_name": True, "extra": "allow"}

    @model_validator(mode="after")
    def _require_identifier(self) -> UserAttributes:
        if not any([self.external_id, self.braze_id, self.user_alias]):
            raise ValueError(
                "At least one of external_id, braze_id, or user_alias is required."
            )
        return self

    def model_dump_for_api(self) -> dict[str, Any]:
        """Serialize for the Braze API, merging custom_attributes into the top level."""
        data = self.model_dump(exclude_none=True, exclude={"custom_attributes"})
        data.update(self.custom_attributes)
        return data


class Event(BaseModel):
    """Event payload for /users/track."""

    external_id: str | None = None
    braze_id: str | None = None
    user_alias: UserAlias | None = None
    app_id: str | None = None
    name: str
    time: datetime
    properties: dict[str, Any] = Field(default_factory=dict)

    model_config = {"populate_by_name": True}

    @model_validator(mode="after")
    def _require_identifier(self) -> Event:
        if not any([self.external_id, self.braze_id, self.user_alias]):
            raise ValueError(
                "At least one of external_id, braze_id, or user_alias is required."
            )
        return self


class Purchase(BaseModel):
    """Purchase payload for /users/track."""

    external_id: str | None = None
    braze_id: str | None = None
    user_alias: UserAlias | None = None
    app_id: str | None = None
    product_id: str
    currency: str = "USD"
    price: float
    quantity: int = 1
    time: datetime
    properties: dict[str, Any] = Field(default_factory=dict)

    model_config = {"populate_by_name": True}

    @model_validator(mode="after")
    def _require_identifier(self) -> Purchase:
        if not any([self.external_id, self.braze_id, self.user_alias]):
            raise ValueError(
                "At least one of external_id, braze_id, or user_alias is required."
            )
        return self


class UserTrackRequest(BaseModel):
    """Request body for POST /users/track."""

    attributes: list[UserAttributes] = Field(default_factory=list)
    events: list[Event] = Field(default_factory=list)
    purchases: list[Purchase] = Field(default_factory=list)

    def model_dump_for_api(self) -> dict[str, Any]:
        """Serialize for the API, using custom serialization for attributes."""
        data: dict[str, Any] = {}
        if self.attributes:
            data["attributes"] = [a.model_dump_for_api() for a in self.attributes]
        if self.events:
            data["events"] = [e.model_dump(exclude_none=True, mode="json") for e in self.events]
        if self.purchases:
            data["purchases"] = [
                p.model_dump(exclude_none=True, mode="json") for p in self.purchases
            ]
        return data


class UserTrackResponse(BaseModel):
    """Response from POST /users/track."""

    message: str = ""
    attributes_processed: int | None = None
    events_processed: int | None = None
    purchases_processed: int | None = None
    errors: list[dict[str, Any]] = Field(default_factory=list)

    model_config = {"populate_by_name": True, "extra": "allow"}

    @property
    def ok(self) -> bool:
        return self.message == "success"


class UserDeleteRequest(BaseModel):
    """Request body for POST /users/delete."""

    external_ids: list[str] = Field(default_factory=list)
    braze_ids: list[str] = Field(default_factory=list)
    user_aliases: list[UserAlias] = Field(default_factory=list)

    @model_validator(mode="after")
    def _require_at_least_one(self) -> UserDeleteRequest:
        if not any([self.external_ids, self.braze_ids, self.user_aliases]):
            raise ValueError("At least one identifier list must be non-empty.")
        return self


class IdentifyUser(BaseModel):
    """A single user identification mapping."""

    external_id: str
    user_alias: UserAlias


class UserIdentifyRequest(BaseModel):
    """Request body for POST /users/identify."""

    aliases_to_identify: list[IdentifyUser]


class UserAliasEntry(BaseModel):
    """A single alias to create."""

    external_id: str
    alias_name: str
    alias_label: str


class UserAliasRequest(BaseModel):
    """Request body for POST /users/alias/new."""

    user_aliases: list[UserAliasEntry]
