from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from brazekit.endpoints.base import AsyncBaseEndpoint, BaseEndpoint

__all__ = [
    "ExportEndpoint",
    "AsyncExportEndpoint",
    "UserExportResponse",
    "CampaignListResponse",
    "CampaignInfo",
    "CanvasListResponse",
    "CanvasInfo",
]


# -- Response models --


class UserExportResponse(BaseModel):
    """Response from POST /users/export/ids."""

    message: str = ""
    users: list[dict[str, Any]] = Field(default_factory=list)

    model_config = {"populate_by_name": True, "extra": "allow"}

    @property
    def ok(self) -> bool:
        return self.message == "success"


class CampaignInfo(BaseModel):
    """A single campaign in the campaign list response."""

    id: str = ""
    name: str = ""
    is_api_campaign: bool = False
    tags: list[str] = Field(default_factory=list)

    model_config = {"populate_by_name": True, "extra": "allow"}


class CampaignListResponse(BaseModel):
    """Response from GET /campaigns/list."""

    message: str = ""
    campaigns: list[CampaignInfo] = Field(default_factory=list)

    model_config = {"populate_by_name": True, "extra": "allow"}

    @property
    def ok(self) -> bool:
        return self.message == "success"


class CanvasInfo(BaseModel):
    """A single canvas in the canvas list response."""

    id: str = ""
    name: str = ""
    tags: list[str] = Field(default_factory=list)

    model_config = {"populate_by_name": True, "extra": "allow"}


class CanvasListResponse(BaseModel):
    """Response from GET /canvas/list."""

    message: str = ""
    canvases: list[CanvasInfo] = Field(default_factory=list)

    model_config = {"populate_by_name": True, "extra": "allow"}

    @property
    def ok(self) -> bool:
        return self.message == "success"


# -- Endpoint classes --


class ExportEndpoint(BaseEndpoint):
    """Sync endpoints for data export."""

    def export_users(
        self,
        external_ids: list[str] | None = None,
        user_aliases: list[dict[str, str]] | None = None,
        fields_to_export: list[str] | None = None,
    ) -> UserExportResponse:
        """POST /users/export/ids — export user profiles by ID."""
        body: dict[str, Any] = {}
        if external_ids:
            body["external_ids"] = external_ids
        if user_aliases:
            body["user_aliases"] = user_aliases
        if fields_to_export:
            body["fields_to_export"] = fields_to_export
        return self._post("/users/export/ids", body, UserExportResponse)

    def list_campaigns(
        self,
        page: int = 0,
        include_archived: bool = False,
        sort_direction: str | None = None,
        last_edit_time_gt: str | None = None,
    ) -> CampaignListResponse:
        """GET /campaigns/list — list campaigns."""
        params: dict[str, Any] = {
            "page": page,
            "include_archived": str(include_archived).lower(),
        }
        if sort_direction:
            params["sort_direction"] = sort_direction
        if last_edit_time_gt:
            params["last_edit.time[gt]"] = last_edit_time_gt
        return self._get("/campaigns/list", params=params, response_model=CampaignListResponse)  # type: ignore[return-value]

    def list_canvases(
        self,
        page: int = 0,
        include_archived: bool = False,
        sort_direction: str | None = None,
    ) -> CanvasListResponse:
        """GET /canvas/list — list Canvases."""
        params: dict[str, Any] = {
            "page": page,
            "include_archived": str(include_archived).lower(),
        }
        if sort_direction:
            params["sort_direction"] = sort_direction
        return self._get("/canvas/list", params=params, response_model=CanvasListResponse)  # type: ignore[return-value]


class AsyncExportEndpoint(AsyncBaseEndpoint):
    """Async endpoints for data export."""

    async def export_users(
        self,
        external_ids: list[str] | None = None,
        user_aliases: list[dict[str, str]] | None = None,
        fields_to_export: list[str] | None = None,
    ) -> UserExportResponse:
        """POST /users/export/ids — export user profiles by ID."""
        body: dict[str, Any] = {}
        if external_ids:
            body["external_ids"] = external_ids
        if user_aliases:
            body["user_aliases"] = user_aliases
        if fields_to_export:
            body["fields_to_export"] = fields_to_export
        return await self._post("/users/export/ids", body, UserExportResponse)

    async def list_campaigns(
        self,
        page: int = 0,
        include_archived: bool = False,
        sort_direction: str | None = None,
        last_edit_time_gt: str | None = None,
    ) -> CampaignListResponse:
        """GET /campaigns/list — list campaigns."""
        params: dict[str, Any] = {
            "page": page,
            "include_archived": str(include_archived).lower(),
        }
        if sort_direction:
            params["sort_direction"] = sort_direction
        if last_edit_time_gt:
            params["last_edit.time[gt]"] = last_edit_time_gt
        return await self._get("/campaigns/list", params=params, response_model=CampaignListResponse)  # type: ignore[return-value]

    async def list_canvases(
        self,
        page: int = 0,
        include_archived: bool = False,
        sort_direction: str | None = None,
    ) -> CanvasListResponse:
        """GET /canvas/list — list Canvases."""
        params: dict[str, Any] = {
            "page": page,
            "include_archived": str(include_archived).lower(),
        }
        if sort_direction:
            params["sort_direction"] = sort_direction
        return await self._get("/canvas/list", params=params, response_model=CanvasListResponse)  # type: ignore[return-value]
