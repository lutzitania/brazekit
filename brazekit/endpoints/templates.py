from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from brazekit.endpoints.base import AsyncBaseEndpoint, BaseEndpoint

__all__ = [
    "TemplatesEndpoint",
    "AsyncTemplatesEndpoint",
    "EmailTemplateInfo",
    "EmailTemplateListResponse",
    "EmailTemplateDetailResponse",
]


class EmailTemplateInfo(BaseModel):
    """Summary of an email template."""

    email_template_id: str = ""
    template_name: str = ""
    created_at: str = ""
    updated_at: str = ""
    tags: list[str] = Field(default_factory=list)

    model_config = {"populate_by_name": True, "extra": "allow"}


class EmailTemplateListResponse(BaseModel):
    """Response from GET /templates/email/list."""

    message: str = ""
    count: int = 0
    templates: list[EmailTemplateInfo] = Field(default_factory=list)

    model_config = {"populate_by_name": True, "extra": "allow"}

    @property
    def ok(self) -> bool:
        return self.message == "success"


class EmailTemplateDetailResponse(BaseModel):
    """Response from GET /templates/email/info."""

    message: str = ""
    email_template_id: str = ""
    template_name: str = ""
    subject: str = ""
    body: str = ""
    plaintext_body: str | None = None
    preheader: str = ""
    created_at: str = ""
    updated_at: str = ""
    tags: list[str] = Field(default_factory=list)

    model_config = {"populate_by_name": True, "extra": "allow"}

    @property
    def ok(self) -> bool:
        return self.message == "success"


class TemplatesEndpoint(BaseEndpoint):
    """Sync endpoints for email template operations."""

    def list_email_templates(
        self,
        modified_after: str | None = None,
        modified_before: str | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> EmailTemplateListResponse:
        """GET /templates/email/list — list email templates."""
        params: dict[str, Any] = {"limit": limit, "offset": offset}
        if modified_after:
            params["modified_after"] = modified_after
        if modified_before:
            params["modified_before"] = modified_before
        return self._get(  # type: ignore[return-value]
            "/templates/email/list", params=params, response_model=EmailTemplateListResponse
        )

    def get_email_template(self, email_template_id: str) -> EmailTemplateDetailResponse:
        """GET /templates/email/info — get email template details."""
        return self._get(  # type: ignore[return-value]
            "/templates/email/info",
            params={"email_template_id": email_template_id},
            response_model=EmailTemplateDetailResponse,
        )


class AsyncTemplatesEndpoint(AsyncBaseEndpoint):
    """Async endpoints for email template operations."""

    async def list_email_templates(
        self,
        modified_after: str | None = None,
        modified_before: str | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> EmailTemplateListResponse:
        """GET /templates/email/list — list email templates."""
        params: dict[str, Any] = {"limit": limit, "offset": offset}
        if modified_after:
            params["modified_after"] = modified_after
        if modified_before:
            params["modified_before"] = modified_before
        return await self._get(  # type: ignore[return-value]
            "/templates/email/list", params=params, response_model=EmailTemplateListResponse
        )

    async def get_email_template(self, email_template_id: str) -> EmailTemplateDetailResponse:
        """GET /templates/email/info — get email template details."""
        return await self._get(  # type: ignore[return-value]
            "/templates/email/info",
            params={"email_template_id": email_template_id},
            response_model=EmailTemplateDetailResponse,
        )
