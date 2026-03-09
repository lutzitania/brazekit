from __future__ import annotations

from brazekit.endpoints.base import AsyncBaseEndpoint, BaseEndpoint
from brazekit.models.common import BrazeResponse
from brazekit.models.user_data import (
    Event,
    Purchase,
    UserAliasEntry,
    UserAliasRequest,
    UserAttributes,
    UserDeleteRequest,
    UserIdentifyRequest,
    UserTrackRequest,
    UserTrackResponse,
)

__all__ = ["UserDataEndpoint", "AsyncUserDataEndpoint"]


class UserDataEndpoint(BaseEndpoint):
    """Sync endpoints for user data operations."""

    def track(
        self,
        attributes: list[UserAttributes] | None = None,
        events: list[Event] | None = None,
        purchases: list[Purchase] | None = None,
    ) -> UserTrackResponse:
        """POST /users/track — create or update user profiles, events, and purchases."""
        req = UserTrackRequest(
            attributes=attributes or [],
            events=events or [],
            purchases=purchases or [],
        )
        return self._post("/users/track", req.model_dump_for_api(), UserTrackResponse)

    def delete(
        self,
        external_ids: list[str] | None = None,
        braze_ids: list[str] | None = None,
    ) -> BrazeResponse:
        """POST /users/delete — delete user profiles."""
        req = UserDeleteRequest(
            external_ids=external_ids or [],
            braze_ids=braze_ids or [],
        )
        return self._post("/users/delete", req.model_dump(exclude_none=True), BrazeResponse)

    def identify(self, aliases_to_identify: list[dict] | None = None) -> BrazeResponse:
        """POST /users/identify — associate aliases with external IDs."""
        req = UserIdentifyRequest(aliases_to_identify=aliases_to_identify or [])  # type: ignore[arg-type]
        return self._post("/users/identify", req.model_dump(exclude_none=True), BrazeResponse)

    def create_aliases(self, user_aliases: list[UserAliasEntry]) -> BrazeResponse:
        """POST /users/alias/new — create new user aliases."""
        req = UserAliasRequest(user_aliases=user_aliases)
        return self._post("/users/alias/new", req.model_dump(exclude_none=True), BrazeResponse)


class AsyncUserDataEndpoint(AsyncBaseEndpoint):
    """Async endpoints for user data operations."""

    async def track(
        self,
        attributes: list[UserAttributes] | None = None,
        events: list[Event] | None = None,
        purchases: list[Purchase] | None = None,
    ) -> UserTrackResponse:
        """POST /users/track — create or update user profiles, events, and purchases."""
        req = UserTrackRequest(
            attributes=attributes or [],
            events=events or [],
            purchases=purchases or [],
        )
        return await self._post("/users/track", req.model_dump_for_api(), UserTrackResponse)

    async def delete(
        self,
        external_ids: list[str] | None = None,
        braze_ids: list[str] | None = None,
    ) -> BrazeResponse:
        """POST /users/delete — delete user profiles."""
        req = UserDeleteRequest(
            external_ids=external_ids or [],
            braze_ids=braze_ids or [],
        )
        return await self._post(
            "/users/delete", req.model_dump(exclude_none=True), BrazeResponse
        )

    async def identify(self, aliases_to_identify: list[dict] | None = None) -> BrazeResponse:
        """POST /users/identify — associate aliases with external IDs."""
        req = UserIdentifyRequest(aliases_to_identify=aliases_to_identify or [])  # type: ignore[arg-type]
        return await self._post(
            "/users/identify", req.model_dump(exclude_none=True), BrazeResponse
        )

    async def create_aliases(self, user_aliases: list[UserAliasEntry]) -> BrazeResponse:
        """POST /users/alias/new — create new user aliases."""
        req = UserAliasRequest(user_aliases=user_aliases)
        return await self._post(
            "/users/alias/new", req.model_dump(exclude_none=True), BrazeResponse
        )
