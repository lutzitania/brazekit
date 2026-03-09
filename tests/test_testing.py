"""Tests for brazekit.testing — MockBrazeClient and factories."""

from __future__ import annotations

from datetime import datetime, timezone

import pytest

from brazekit.models.common import BrazeResponse, UserAlias
from brazekit.models.messaging import MessageSendResponse
from brazekit.models.user_data import UserAttributes, UserTrackResponse
from brazekit.testing import (
    MockBrazeClient,
    RecordedCall,
    make_event,
    make_purchase,
    make_user_alias,
    make_user_alias_entry,
    make_user_attributes,
)


class TestMockBrazeClient:
    """Tests for MockBrazeClient."""

    def test_initial_state(self) -> None:
        client = MockBrazeClient()
        assert client.calls == []

    def test_users_track_records_call(self) -> None:
        client = MockBrazeClient()
        attrs = [UserAttributes(external_id="u1")]
        resp = client.users.track(attributes=attrs)

        assert len(client.calls) == 1
        assert client.calls[0].endpoint == "/users/track"
        assert client.calls[0].method == "POST"
        assert isinstance(resp, UserTrackResponse)
        assert resp.ok is True
        assert resp.attributes_processed == 1

    def test_users_track_counts_items(self) -> None:
        client = MockBrazeClient()
        attrs = [
            UserAttributes(external_id="u1"),
            UserAttributes(external_id="u2"),
            UserAttributes(external_id="u3"),
        ]
        resp = client.users.track(attributes=attrs)
        assert resp.attributes_processed == 3

    def test_users_delete_records_call(self) -> None:
        client = MockBrazeClient()
        resp = client.users.delete(external_ids=["u1"])

        assert len(client.calls) == 1
        assert client.calls[0].endpoint == "/users/delete"
        assert isinstance(resp, BrazeResponse)
        assert resp.ok is True

    def test_users_identify_records_call(self) -> None:
        client = MockBrazeClient()
        resp = client.users.identify(aliases_to_identify=[])

        assert len(client.calls) == 1
        assert client.calls[0].endpoint == "/users/identify"

    def test_users_create_aliases_records_call(self) -> None:
        client = MockBrazeClient()
        resp = client.users.create_aliases(user_aliases=[])

        assert len(client.calls) == 1
        assert client.calls[0].endpoint == "/users/alias/new"

    def test_messaging_send_records_call(self) -> None:
        client = MockBrazeClient()
        resp = client.messaging.send(messages="dummy")

        assert len(client.calls) == 1
        assert client.calls[0].endpoint == "/messages/send"
        assert isinstance(resp, MessageSendResponse)
        assert resp.dispatch_id == "mock-dispatch-id"

    def test_messaging_trigger_campaign_records_call(self) -> None:
        client = MockBrazeClient()
        resp = client.messaging.trigger_campaign(campaign_id="camp-1")

        assert len(client.calls) == 1
        assert client.calls[0].endpoint == "/campaigns/trigger/send"

    def test_messaging_trigger_canvas_records_call(self) -> None:
        client = MockBrazeClient()
        resp = client.messaging.trigger_canvas(canvas_id="cvs-1")

        assert len(client.calls) == 1
        assert client.calls[0].endpoint == "/canvas/trigger/send"

    def test_export_users_records_call(self) -> None:
        client = MockBrazeClient()
        resp = client.export.export_users(external_ids=["u1"])

        assert len(client.calls) == 1
        assert client.calls[0].endpoint == "/users/export/ids"

    def test_export_list_campaigns_records_call(self) -> None:
        client = MockBrazeClient()
        resp = client.export.list_campaigns()

        assert len(client.calls) == 1
        assert client.calls[0].endpoint == "/campaigns/list"

    def test_export_list_canvases_records_call(self) -> None:
        client = MockBrazeClient()
        resp = client.export.list_canvases()

        assert len(client.calls) == 1
        assert client.calls[0].endpoint == "/canvas/list"

    def test_multiple_calls_accumulate(self) -> None:
        client = MockBrazeClient()
        client.users.track(attributes=[])
        client.users.delete(external_ids=["u1"])
        client.messaging.send(messages="x")

        assert len(client.calls) == 3

    def test_reset_clears_calls(self) -> None:
        client = MockBrazeClient()
        client.users.track(attributes=[])
        client.users.delete(external_ids=["u1"])
        assert len(client.calls) == 2

        client.reset()
        assert len(client.calls) == 0

    def test_context_manager(self) -> None:
        with MockBrazeClient() as client:
            client.users.track(attributes=[])
            assert len(client.calls) == 1

    def test_close_is_noop(self) -> None:
        client = MockBrazeClient()
        client.close()  # Should not raise

    def test_calls_shared_across_endpoints(self) -> None:
        """All endpoints record to the same calls list."""
        client = MockBrazeClient()
        client.users.track(attributes=[])
        client.messaging.send(messages="x")
        client.export.export_users(external_ids=["u1"])

        assert len(client.calls) == 3
        endpoints = [c.endpoint for c in client.calls]
        assert "/users/track" in endpoints
        assert "/messages/send" in endpoints
        assert "/users/export/ids" in endpoints


class TestRecordedCall:
    """Tests for RecordedCall dataclass."""

    def test_creation(self) -> None:
        call = RecordedCall(
            endpoint="/users/track",
            method="POST",
            kwargs={"attributes": []},
        )
        assert call.endpoint == "/users/track"
        assert call.method == "POST"
        assert call.kwargs == {"attributes": []}

    def test_default_kwargs(self) -> None:
        call = RecordedCall(endpoint="/test", method="GET")
        assert call.kwargs == {}


class TestFactories:
    """Tests for testing factory functions."""

    def test_make_user_attributes_defaults(self) -> None:
        attrs = make_user_attributes()
        assert attrs.external_id is not None
        assert attrs.external_id.startswith("test-user-")
        assert attrs.email is not None
        assert attrs.email.endswith("@example.com")

    def test_make_user_attributes_custom(self) -> None:
        attrs = make_user_attributes(external_id="custom-id", email="me@test.com")
        assert attrs.external_id == "custom-id"
        assert attrs.email == "me@test.com"

    def test_make_user_attributes_unique(self) -> None:
        a1 = make_user_attributes()
        a2 = make_user_attributes()
        assert a1.external_id != a2.external_id

    def test_make_event_defaults(self) -> None:
        event = make_event()
        assert event.external_id is not None
        assert event.name == "test_event"
        assert event.time is not None
        assert event.properties == {}

    def test_make_event_custom(self) -> None:
        now = datetime.now(timezone.utc)
        event = make_event(
            external_id="u1",
            name="purchase",
            time=now,
            properties={"item": "shirt"},
        )
        assert event.external_id == "u1"
        assert event.name == "purchase"
        assert event.time == now
        assert event.properties["item"] == "shirt"

    def test_make_purchase_defaults(self) -> None:
        purchase = make_purchase()
        assert purchase.external_id is not None
        assert purchase.product_id == "test_product"
        assert purchase.price == 9.99
        assert purchase.currency == "USD"
        assert purchase.time is not None

    def test_make_purchase_custom(self) -> None:
        purchase = make_purchase(
            external_id="u1",
            product_id="premium",
            price=49.99,
            currency="EUR",
        )
        assert purchase.external_id == "u1"
        assert purchase.product_id == "premium"
        assert purchase.price == 49.99
        assert purchase.currency == "EUR"

    def test_make_user_alias(self) -> None:
        alias = make_user_alias()
        assert alias.alias_name.startswith("alias-")
        assert alias.alias_label == "default"

    def test_make_user_alias_custom(self) -> None:
        alias = make_user_alias(alias_name="my-name", alias_label="my-label")
        assert alias.alias_name == "my-name"
        assert alias.alias_label == "my-label"

    def test_make_user_alias_entry(self) -> None:
        entry = make_user_alias_entry()
        assert entry.external_id is not None
        assert entry.alias_name.startswith("alias-")
        assert entry.alias_label == "default"

    def test_make_user_alias_entry_custom(self) -> None:
        entry = make_user_alias_entry(
            external_id="u1",
            alias_name="my-alias",
            alias_label="custom",
        )
        assert entry.external_id == "u1"
        assert entry.alias_name == "my-alias"
        assert entry.alias_label == "custom"
