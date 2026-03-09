"""Tests for brazekit.endpoints.messaging — /messages/send, campaign/canvas trigger."""

from __future__ import annotations

import json

import httpx
import pytest

from brazekit.endpoints.messaging import MessagingEndpoint
from brazekit.errors import BrazeAPIError
from brazekit.models.messaging import (
    ApplePush,
    EmailMessage,
    Messages,
    Recipient,
)
from brazekit.rate_limit import RateLimiter
from brazekit.retry import RetryPolicy


def _make_endpoint(handler) -> MessagingEndpoint:
    """Create a MessagingEndpoint with a mock transport handler."""
    transport = httpx.MockTransport(handler)
    client = httpx.Client(
        headers={
            "Authorization": "Bearer test-key",
            "Content-Type": "application/json",
        },
        transport=transport,
    )
    return MessagingEndpoint(
        client=client,
        base_url="https://rest.fake.braze.com",
        rate_limiter=RateLimiter(),
        retry_policy=RetryPolicy(max_retries=0),
    )


class TestMessagesSend:
    """Tests for /messages/send endpoint."""

    def test_send_success(self) -> None:
        captured: list[httpx.Request] = []

        def handler(request: httpx.Request) -> httpx.Response:
            captured.append(request)
            return httpx.Response(
                200,
                json={"message": "success", "dispatch_id": "d-123"},
                headers={"Content-Type": "application/json"},
            )

        endpoint = _make_endpoint(handler)
        msgs = Messages(apple_push=ApplePush(alert="Hello"))
        resp = endpoint.send(
            messages=msgs,
            external_user_ids=["u1", "u2"],
        )

        assert resp.ok is True
        assert resp.dispatch_id == "d-123"
        assert captured[0].url.path == "/messages/send"

    def test_send_body_includes_messages(self) -> None:
        captured: list[httpx.Request] = []

        def handler(request: httpx.Request) -> httpx.Response:
            captured.append(request)
            return httpx.Response(
                200,
                json={"message": "success"},
                headers={"Content-Type": "application/json"},
            )

        endpoint = _make_endpoint(handler)
        msgs = Messages(email=EmailMessage(subject="Welcome"))
        endpoint.send(
            messages=msgs,
            external_user_ids=["u1"],
        )

        body = json.loads(captured[0].content)
        assert "messages" in body
        assert body["external_user_ids"] == ["u1"]

    def test_send_with_broadcast(self) -> None:
        captured: list[httpx.Request] = []

        def handler(request: httpx.Request) -> httpx.Response:
            captured.append(request)
            return httpx.Response(
                200,
                json={"message": "success"},
                headers={"Content-Type": "application/json"},
            )

        endpoint = _make_endpoint(handler)
        msgs = Messages(apple_push=ApplePush(alert="Broadcast"))
        endpoint.send(
            messages=msgs,
            broadcast=True,
        )

        body = json.loads(captured[0].content)
        assert body["broadcast"] is True

    def test_send_error(self) -> None:
        def handler(request: httpx.Request) -> httpx.Response:
            return httpx.Response(
                401,
                json={"message": "Unauthorized"},
                headers={"Content-Type": "application/json"},
            )

        endpoint = _make_endpoint(handler)
        msgs = Messages(apple_push=ApplePush(alert="test"))

        with pytest.raises(BrazeAPIError) as exc_info:
            endpoint.send(messages=msgs, external_user_ids=["u1"])
        assert exc_info.value.status_code == 401


class TestCampaignTrigger:
    """Tests for /campaigns/trigger/send endpoint."""

    def test_trigger_campaign_success(self) -> None:
        captured: list[httpx.Request] = []

        def handler(request: httpx.Request) -> httpx.Response:
            captured.append(request)
            return httpx.Response(
                200,
                json={"message": "success"},
                headers={"Content-Type": "application/json"},
            )

        endpoint = _make_endpoint(handler)
        resp = endpoint.trigger_campaign(
            campaign_id="camp-abc",
            recipients=[Recipient(external_user_id="u1")],
        )

        assert resp.ok is True
        assert captured[0].url.path == "/campaigns/trigger/send"
        body = json.loads(captured[0].content)
        assert body["campaign_id"] == "camp-abc"

    def test_trigger_campaign_with_properties(self) -> None:
        captured: list[httpx.Request] = []

        def handler(request: httpx.Request) -> httpx.Response:
            captured.append(request)
            return httpx.Response(
                200,
                json={"message": "success"},
                headers={"Content-Type": "application/json"},
            )

        endpoint = _make_endpoint(handler)
        endpoint.trigger_campaign(
            campaign_id="camp-1",
            trigger_properties={"code": "SAVE20"},
        )

        body = json.loads(captured[0].content)
        assert body["trigger_properties"]["code"] == "SAVE20"

    def test_trigger_campaign_broadcast(self) -> None:
        captured: list[httpx.Request] = []

        def handler(request: httpx.Request) -> httpx.Response:
            captured.append(request)
            return httpx.Response(
                200,
                json={"message": "success"},
                headers={"Content-Type": "application/json"},
            )

        endpoint = _make_endpoint(handler)
        endpoint.trigger_campaign(
            campaign_id="camp-1",
            broadcast=True,
        )

        body = json.loads(captured[0].content)
        assert body["broadcast"] is True


class TestCanvasTrigger:
    """Tests for /canvas/trigger/send endpoint."""

    def test_trigger_canvas_success(self) -> None:
        captured: list[httpx.Request] = []

        def handler(request: httpx.Request) -> httpx.Response:
            captured.append(request)
            return httpx.Response(
                200,
                json={"message": "success"},
                headers={"Content-Type": "application/json"},
            )

        endpoint = _make_endpoint(handler)
        resp = endpoint.trigger_canvas(
            canvas_id="cvs-123",
            recipients=[Recipient(external_user_id="u1")],
        )

        assert resp.ok is True
        assert captured[0].url.path == "/canvas/trigger/send"
        body = json.loads(captured[0].content)
        assert body["canvas_id"] == "cvs-123"

    def test_trigger_canvas_with_entry_properties(self) -> None:
        captured: list[httpx.Request] = []

        def handler(request: httpx.Request) -> httpx.Response:
            captured.append(request)
            return httpx.Response(
                200,
                json={"message": "success"},
                headers={"Content-Type": "application/json"},
            )

        endpoint = _make_endpoint(handler)
        endpoint.trigger_canvas(
            canvas_id="cvs-1",
            canvas_entry_properties={"step": "welcome"},
            trigger_properties={"discount": 10},
        )

        body = json.loads(captured[0].content)
        assert body["canvas_entry_properties"]["step"] == "welcome"
        assert body["trigger_properties"]["discount"] == 10
