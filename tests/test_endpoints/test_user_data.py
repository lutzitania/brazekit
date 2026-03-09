"""Tests for brazekit.endpoints.user_data — /users/track, /users/delete, etc."""

from __future__ import annotations

import json
from typing import Any

import httpx
import pytest

from brazekit.client import BrazeClient
from brazekit.config import BrazeConfig
from brazekit.endpoints.user_data import UserDataEndpoint
from brazekit.errors import BrazeAPIError, BrazeRateLimitError
from brazekit.models.common import UserAlias
from brazekit.models.user_data import (
    UserAliasEntry,
    UserAttributes,
    UserTrackResponse,
)
from brazekit.rate_limit import RateLimiter
from brazekit.retry import RetryPolicy

from tests.conftest import make_mock_transport


def _make_endpoint(handler) -> UserDataEndpoint:
    """Create a UserDataEndpoint with a mock transport handler."""
    transport = httpx.MockTransport(handler)
    client = httpx.Client(
        headers={
            "Authorization": "Bearer test-key",
            "Content-Type": "application/json",
        },
        transport=transport,
    )
    return UserDataEndpoint(
        client=client,
        base_url="https://rest.fake.braze.com",
        rate_limiter=RateLimiter(),
        retry_policy=RetryPolicy(max_retries=0),
    )


class TestUsersTrack:
    """Tests for /users/track endpoint."""

    def test_track_attributes_success(self) -> None:
        captured: list[httpx.Request] = []

        def handler(request: httpx.Request) -> httpx.Response:
            captured.append(request)
            return httpx.Response(
                200,
                json={
                    "message": "success",
                    "attributes_processed": 1,
                    "events_processed": 0,
                    "purchases_processed": 0,
                },
                headers={"Content-Type": "application/json"},
            )

        endpoint = _make_endpoint(handler)
        resp = endpoint.track(attributes=[UserAttributes(external_id="u1")])

        assert isinstance(resp, UserTrackResponse)
        assert resp.ok is True
        assert resp.attributes_processed == 1
        assert len(captured) == 1
        assert captured[0].url.path == "/users/track"

    def test_track_sends_correct_body(self) -> None:
        captured: list[httpx.Request] = []

        def handler(request: httpx.Request) -> httpx.Response:
            captured.append(request)
            return httpx.Response(
                200,
                json={"message": "success", "attributes_processed": 1},
                headers={"Content-Type": "application/json"},
            )

        endpoint = _make_endpoint(handler)
        endpoint.track(
            attributes=[
                UserAttributes(external_id="u1", email="a@b.com")
            ]
        )

        body = json.loads(captured[0].content)
        assert "attributes" in body
        assert body["attributes"][0]["external_id"] == "u1"
        assert body["attributes"][0]["email"] == "a@b.com"

    def test_track_error_response(self) -> None:
        def handler(request: httpx.Request) -> httpx.Response:
            return httpx.Response(
                400,
                json={"message": "Invalid request"},
                headers={"Content-Type": "application/json"},
            )

        endpoint = _make_endpoint(handler)
        with pytest.raises(BrazeAPIError) as exc_info:
            endpoint.track(attributes=[UserAttributes(external_id="u1")])
        assert exc_info.value.status_code == 400

    def test_track_rate_limit_error(self) -> None:
        def handler(request: httpx.Request) -> httpx.Response:
            return httpx.Response(
                429,
                json={"message": "Rate limit exceeded"},
                headers={"Content-Type": "application/json"},
            )

        endpoint = _make_endpoint(handler)
        with pytest.raises(BrazeRateLimitError):
            endpoint.track(attributes=[UserAttributes(external_id="u1")])


class TestUsersDelete:
    """Tests for /users/delete endpoint."""

    def test_delete_by_external_ids(self) -> None:
        captured: list[httpx.Request] = []

        def handler(request: httpx.Request) -> httpx.Response:
            captured.append(request)
            return httpx.Response(
                200,
                json={"message": "success"},
                headers={"Content-Type": "application/json"},
            )

        endpoint = _make_endpoint(handler)
        resp = endpoint.delete(external_ids=["u1", "u2"])

        assert resp.ok is True
        body = json.loads(captured[0].content)
        assert body["external_ids"] == ["u1", "u2"]
        assert captured[0].url.path == "/users/delete"

    def test_delete_by_braze_ids(self) -> None:
        captured: list[httpx.Request] = []

        def handler(request: httpx.Request) -> httpx.Response:
            captured.append(request)
            return httpx.Response(
                200,
                json={"message": "success"},
                headers={"Content-Type": "application/json"},
            )

        endpoint = _make_endpoint(handler)
        resp = endpoint.delete(braze_ids=["b1"])

        assert resp.ok is True
        body = json.loads(captured[0].content)
        assert body["braze_ids"] == ["b1"]


class TestUsersIdentify:
    """Tests for /users/identify endpoint."""

    def test_identify_sends_correct_path(self) -> None:
        captured: list[httpx.Request] = []

        def handler(request: httpx.Request) -> httpx.Response:
            captured.append(request)
            return httpx.Response(
                200,
                json={"message": "success"},
                headers={"Content-Type": "application/json"},
            )

        endpoint = _make_endpoint(handler)
        resp = endpoint.identify(
            aliases_to_identify=[
                {
                    "external_id": "u1",
                    "user_alias": {"alias_name": "a", "alias_label": "l"},
                }
            ]
        )

        assert resp.ok is True
        assert captured[0].url.path == "/users/identify"


class TestUsersCreateAliases:
    """Tests for /users/alias/new endpoint."""

    def test_create_aliases(self) -> None:
        captured: list[httpx.Request] = []

        def handler(request: httpx.Request) -> httpx.Response:
            captured.append(request)
            return httpx.Response(
                200,
                json={"message": "success"},
                headers={"Content-Type": "application/json"},
            )

        endpoint = _make_endpoint(handler)
        entry = UserAliasEntry(
            external_id="u1", alias_name="my-alias", alias_label="label"
        )
        resp = endpoint.create_aliases(user_aliases=[entry])

        assert resp.ok is True
        assert captured[0].url.path == "/users/alias/new"
        body = json.loads(captured[0].content)
        assert body["user_aliases"][0]["alias_name"] == "my-alias"
