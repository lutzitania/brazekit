"""Tests for brazekit.endpoints.export — Export endpoints."""

from __future__ import annotations

import json

import httpx
import pytest

from brazekit.endpoints.export import (
    CampaignListResponse,
    CanvasListResponse,
    ExportEndpoint,
    UserExportResponse,
)
from brazekit.errors import BrazeAPIError
from brazekit.rate_limit import RateLimiter
from brazekit.retry import RetryPolicy


def _make_endpoint(handler) -> ExportEndpoint:
    """Create an ExportEndpoint with a mock transport handler."""
    transport = httpx.MockTransport(handler)
    client = httpx.Client(
        headers={
            "Authorization": "Bearer test-key",
            "Content-Type": "application/json",
        },
        transport=transport,
    )
    return ExportEndpoint(
        client=client,
        base_url="https://rest.fake.braze.com",
        rate_limiter=RateLimiter(),
        retry_policy=RetryPolicy(max_retries=0),
    )


class TestExportUsers:
    """Tests for /users/export/ids endpoint."""

    def test_export_by_external_ids(self) -> None:
        captured: list[httpx.Request] = []

        def handler(request: httpx.Request) -> httpx.Response:
            captured.append(request)
            return httpx.Response(
                200,
                json={
                    "message": "success",
                    "users": [
                        {"external_id": "u1", "email": "a@b.com"},
                        {"external_id": "u2", "email": "c@d.com"},
                    ],
                },
                headers={"Content-Type": "application/json"},
            )

        endpoint = _make_endpoint(handler)
        resp = endpoint.export_users(external_ids=["u1", "u2"])

        assert isinstance(resp, UserExportResponse)
        assert resp.ok is True
        assert len(resp.users) == 2
        assert captured[0].url.path == "/users/export/ids"

    def test_export_sends_correct_body(self) -> None:
        captured: list[httpx.Request] = []

        def handler(request: httpx.Request) -> httpx.Response:
            captured.append(request)
            return httpx.Response(
                200,
                json={"message": "success", "users": []},
                headers={"Content-Type": "application/json"},
            )

        endpoint = _make_endpoint(handler)
        endpoint.export_users(
            external_ids=["u1"],
            fields_to_export=["email", "first_name"],
        )

        body = json.loads(captured[0].content)
        assert body["external_ids"] == ["u1"]
        assert body["fields_to_export"] == ["email", "first_name"]

    def test_export_with_user_aliases(self) -> None:
        captured: list[httpx.Request] = []

        def handler(request: httpx.Request) -> httpx.Response:
            captured.append(request)
            return httpx.Response(
                200,
                json={"message": "success", "users": []},
                headers={"Content-Type": "application/json"},
            )

        endpoint = _make_endpoint(handler)
        endpoint.export_users(
            user_aliases=[{"alias_name": "a", "alias_label": "l"}],
        )

        body = json.loads(captured[0].content)
        assert "user_aliases" in body

    def test_export_error(self) -> None:
        def handler(request: httpx.Request) -> httpx.Response:
            return httpx.Response(
                400,
                json={"message": "Bad request"},
                headers={"Content-Type": "application/json"},
            )

        endpoint = _make_endpoint(handler)
        with pytest.raises(BrazeAPIError):
            endpoint.export_users(external_ids=["u1"])


class TestListCampaigns:
    """Tests for /campaigns/list endpoint."""

    def test_list_campaigns_success(self) -> None:
        captured: list[httpx.Request] = []

        def handler(request: httpx.Request) -> httpx.Response:
            captured.append(request)
            return httpx.Response(
                200,
                json={
                    "message": "success",
                    "campaigns": [
                        {
                            "id": "camp-1",
                            "name": "Welcome Campaign",
                            "is_api_campaign": True,
                            "tags": ["onboarding"],
                        },
                    ],
                },
                headers={"Content-Type": "application/json"},
            )

        endpoint = _make_endpoint(handler)
        resp = endpoint.list_campaigns()

        assert isinstance(resp, CampaignListResponse)
        assert resp.ok is True
        assert len(resp.campaigns) == 1
        assert resp.campaigns[0].name == "Welcome Campaign"
        assert resp.campaigns[0].is_api_campaign is True
        # Should be a GET request
        assert captured[0].method == "GET"
        assert "/campaigns/list" in str(captured[0].url)

    def test_list_campaigns_with_params(self) -> None:
        captured: list[httpx.Request] = []

        def handler(request: httpx.Request) -> httpx.Response:
            captured.append(request)
            return httpx.Response(
                200,
                json={"message": "success", "campaigns": []},
                headers={"Content-Type": "application/json"},
            )

        endpoint = _make_endpoint(handler)
        endpoint.list_campaigns(
            page=2,
            include_archived=True,
            sort_direction="desc",
        )

        url = str(captured[0].url)
        assert "page=2" in url
        assert "include_archived=true" in url
        assert "sort_direction=desc" in url

    def test_list_campaigns_empty(self) -> None:
        def handler(request: httpx.Request) -> httpx.Response:
            return httpx.Response(
                200,
                json={"message": "success", "campaigns": []},
                headers={"Content-Type": "application/json"},
            )

        endpoint = _make_endpoint(handler)
        resp = endpoint.list_campaigns()

        assert resp.ok is True
        assert resp.campaigns == []


class TestListCanvases:
    """Tests for /canvas/list endpoint."""

    def test_list_canvases_success(self) -> None:
        captured: list[httpx.Request] = []

        def handler(request: httpx.Request) -> httpx.Response:
            captured.append(request)
            return httpx.Response(
                200,
                json={
                    "message": "success",
                    "canvases": [
                        {
                            "id": "cvs-1",
                            "name": "Onboarding Flow",
                            "tags": ["lifecycle"],
                        },
                    ],
                },
                headers={"Content-Type": "application/json"},
            )

        endpoint = _make_endpoint(handler)
        resp = endpoint.list_canvases()

        assert isinstance(resp, CanvasListResponse)
        assert resp.ok is True
        assert len(resp.canvases) == 1
        assert resp.canvases[0].name == "Onboarding Flow"
        assert captured[0].method == "GET"

    def test_list_canvases_with_params(self) -> None:
        captured: list[httpx.Request] = []

        def handler(request: httpx.Request) -> httpx.Response:
            captured.append(request)
            return httpx.Response(
                200,
                json={"message": "success", "canvases": []},
                headers={"Content-Type": "application/json"},
            )

        endpoint = _make_endpoint(handler)
        endpoint.list_canvases(
            page=1,
            include_archived=True,
            sort_direction="asc",
        )

        url = str(captured[0].url)
        assert "page=1" in url
        assert "include_archived=true" in url
        assert "sort_direction=asc" in url


class TestExportResponseModels:
    """Tests for export response model validation."""

    def test_user_export_response_ok(self) -> None:
        resp = UserExportResponse(
            message="success",
            users=[{"external_id": "u1", "email": "a@b.com"}],
        )
        assert resp.ok is True
        assert len(resp.users) == 1

    def test_user_export_response_not_ok(self) -> None:
        resp = UserExportResponse(message="error")
        assert resp.ok is False
        assert resp.users == []

    def test_campaign_list_response(self) -> None:
        resp = CampaignListResponse.model_validate(
            {
                "message": "success",
                "campaigns": [
                    {"id": "c1", "name": "Test", "is_api_campaign": False, "tags": []},
                ],
            }
        )
        assert resp.ok is True
        assert resp.campaigns[0].id == "c1"

    def test_canvas_list_response(self) -> None:
        resp = CanvasListResponse.model_validate(
            {
                "message": "success",
                "canvases": [{"id": "v1", "name": "Flow", "tags": ["a"]}],
            }
        )
        assert resp.ok is True
        assert resp.canvases[0].tags == ["a"]
