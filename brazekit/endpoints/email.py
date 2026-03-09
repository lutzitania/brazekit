from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from brazekit.endpoints.base import AsyncBaseEndpoint, BaseEndpoint
from brazekit.models.common import BrazeResponse

__all__ = [
    "EmailEndpoint",
    "AsyncEmailEndpoint",
    "EmailStatusResponse",
]


class EmailStatusResponse(BaseModel):
    """Response from GET /email/status."""

    message: str = ""

    model_config = {"populate_by_name": True, "extra": "allow"}

    @property
    def ok(self) -> bool:
        return self.message == "success"


class EmailEndpoint(BaseEndpoint):
    """Sync endpoints for email management."""

    def change_email_status(
        self,
        email: str,
        subscription_state: str,
    ) -> BrazeResponse:
        """POST /email/status — change a user's email subscription status."""
        body: dict[str, Any] = {
            "email": email,
            "subscription_state": subscription_state,
        }
        return self._post("/email/status", body, BrazeResponse)

    def remove_hard_bounce(self, email: str) -> BrazeResponse:
        """POST /email/bounce/remove — remove an email from the hard-bounce list."""
        return self._post("/email/bounce/remove", {"email": email}, BrazeResponse)

    def remove_spam(self, email: str) -> BrazeResponse:
        """POST /email/spam/remove — remove an email from the spam list."""
        return self._post("/email/spam/remove", {"email": email}, BrazeResponse)


class AsyncEmailEndpoint(AsyncBaseEndpoint):
    """Async endpoints for email management."""

    async def change_email_status(
        self,
        email: str,
        subscription_state: str,
    ) -> BrazeResponse:
        """POST /email/status — change a user's email subscription status."""
        body: dict[str, Any] = {
            "email": email,
            "subscription_state": subscription_state,
        }
        return await self._post("/email/status", body, BrazeResponse)

    async def remove_hard_bounce(self, email: str) -> BrazeResponse:
        """POST /email/bounce/remove — remove an email from the hard-bounce list."""
        return await self._post("/email/bounce/remove", {"email": email}, BrazeResponse)

    async def remove_spam(self, email: str) -> BrazeResponse:
        """POST /email/spam/remove — remove an email from the spam list."""
        return await self._post("/email/spam/remove", {"email": email}, BrazeResponse)
