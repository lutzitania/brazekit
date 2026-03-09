"""Tests for brazekit.models.user_data — UserAttributes, Event, Purchase validation."""

from __future__ import annotations

from datetime import datetime, timezone

import pytest
from pydantic import ValidationError

from brazekit.models.common import UserAlias
from brazekit.models.user_data import (
    Event,
    IdentifyUser,
    Purchase,
    UserAliasEntry,
    UserAliasRequest,
    UserAttributes,
    UserDeleteRequest,
    UserIdentifyRequest,
    UserTrackRequest,
    UserTrackResponse,
)


class TestUserAttributes:
    """Tests for UserAttributes model."""

    def test_valid_with_external_id(self) -> None:
        attrs = UserAttributes(external_id="user-1")
        assert attrs.external_id == "user-1"

    def test_valid_with_braze_id(self) -> None:
        attrs = UserAttributes(braze_id="braze-123")
        assert attrs.braze_id == "braze-123"

    def test_valid_with_user_alias(self) -> None:
        alias = UserAlias(alias_name="my-alias", alias_label="label")
        attrs = UserAttributes(user_alias=alias)
        assert attrs.user_alias == alias

    def test_requires_at_least_one_identifier(self) -> None:
        with pytest.raises(ValidationError, match="At least one of"):
            UserAttributes()

    def test_optional_profile_fields(self) -> None:
        attrs = UserAttributes(
            external_id="u1",
            email="test@example.com",
            first_name="John",
            last_name="Doe",
            phone="+1234567890",
            country="US",
            city="NYC",
            language="en",
        )
        assert attrs.email == "test@example.com"
        assert attrs.first_name == "John"
        assert attrs.country == "US"

    def test_custom_attributes(self) -> None:
        attrs = UserAttributes(
            external_id="u1",
            custom_attributes={"plan": "premium", "score": 42},
        )
        assert attrs.custom_attributes["plan"] == "premium"
        assert attrs.custom_attributes["score"] == 42

    def test_model_dump_for_api_merges_custom_attrs(self) -> None:
        attrs = UserAttributes(
            external_id="u1",
            email="a@b.com",
            custom_attributes={"level": 5},
        )
        dumped = attrs.model_dump_for_api()
        assert dumped["external_id"] == "u1"
        assert dumped["email"] == "a@b.com"
        assert dumped["level"] == 5
        assert "custom_attributes" not in dumped

    def test_model_dump_for_api_excludes_none(self) -> None:
        attrs = UserAttributes(external_id="u1")
        dumped = attrs.model_dump_for_api()
        assert "email" not in dumped
        assert "first_name" not in dumped

    def test_default_custom_attributes_empty(self) -> None:
        attrs = UserAttributes(external_id="u1")
        assert attrs.custom_attributes == {}

    def test_gender_field(self) -> None:
        attrs = UserAttributes(external_id="u1", gender="M")
        assert attrs.gender == "M"

    def test_subscribe_fields(self) -> None:
        attrs = UserAttributes(
            external_id="u1",
            email_subscribe="opted_in",
            push_subscribe="subscribed",
        )
        assert attrs.email_subscribe == "opted_in"
        assert attrs.push_subscribe == "subscribed"


class TestEvent:
    """Tests for Event model."""

    def test_valid_event(self) -> None:
        now = datetime.now(timezone.utc)
        event = Event(external_id="u1", name="purchase_made", time=now)
        assert event.name == "purchase_made"
        assert event.time == now

    def test_requires_identifier(self) -> None:
        with pytest.raises(ValidationError, match="At least one of"):
            Event(name="test", time=datetime.now(timezone.utc))

    def test_with_braze_id(self) -> None:
        event = Event(
            braze_id="braze-1",
            name="click",
            time=datetime.now(timezone.utc),
        )
        assert event.braze_id == "braze-1"

    def test_with_user_alias(self) -> None:
        alias = UserAlias(alias_name="a", alias_label="l")
        event = Event(
            user_alias=alias,
            name="view",
            time=datetime.now(timezone.utc),
        )
        assert event.user_alias == alias

    def test_requires_name(self) -> None:
        with pytest.raises(ValidationError):
            Event(external_id="u1", time=datetime.now(timezone.utc))  # type: ignore[call-arg]

    def test_requires_time(self) -> None:
        with pytest.raises(ValidationError):
            Event(external_id="u1", name="test")  # type: ignore[call-arg]

    def test_properties_default_empty(self) -> None:
        event = Event(external_id="u1", name="e", time=datetime.now(timezone.utc))
        assert event.properties == {}

    def test_properties_with_data(self) -> None:
        event = Event(
            external_id="u1",
            name="e",
            time=datetime.now(timezone.utc),
            properties={"color": "red", "count": 3},
        )
        assert event.properties["color"] == "red"

    def test_app_id_optional(self) -> None:
        event = Event(
            external_id="u1",
            name="e",
            time=datetime.now(timezone.utc),
            app_id="my-app",
        )
        assert event.app_id == "my-app"


class TestPurchase:
    """Tests for Purchase model."""

    def test_valid_purchase(self) -> None:
        now = datetime.now(timezone.utc)
        purchase = Purchase(
            external_id="u1",
            product_id="sku-123",
            price=19.99,
            time=now,
        )
        assert purchase.product_id == "sku-123"
        assert purchase.price == 19.99
        assert purchase.currency == "USD"
        assert purchase.quantity == 1

    def test_requires_identifier(self) -> None:
        with pytest.raises(ValidationError, match="At least one of"):
            Purchase(
                product_id="p1",
                price=10.0,
                time=datetime.now(timezone.utc),
            )

    def test_custom_currency(self) -> None:
        purchase = Purchase(
            external_id="u1",
            product_id="p1",
            price=5.0,
            currency="EUR",
            time=datetime.now(timezone.utc),
        )
        assert purchase.currency == "EUR"

    def test_custom_quantity(self) -> None:
        purchase = Purchase(
            external_id="u1",
            product_id="p1",
            price=5.0,
            quantity=3,
            time=datetime.now(timezone.utc),
        )
        assert purchase.quantity == 3

    def test_requires_product_id(self) -> None:
        with pytest.raises(ValidationError):
            Purchase(
                external_id="u1",
                price=10.0,
                time=datetime.now(timezone.utc),
            )  # type: ignore[call-arg]

    def test_requires_price(self) -> None:
        with pytest.raises(ValidationError):
            Purchase(
                external_id="u1",
                product_id="p1",
                time=datetime.now(timezone.utc),
            )  # type: ignore[call-arg]

    def test_properties_default_empty(self) -> None:
        p = Purchase(
            external_id="u1",
            product_id="p1",
            price=1.0,
            time=datetime.now(timezone.utc),
        )
        assert p.properties == {}

    def test_properties_with_data(self) -> None:
        p = Purchase(
            external_id="u1",
            product_id="p1",
            price=1.0,
            time=datetime.now(timezone.utc),
            properties={"size": "L"},
        )
        assert p.properties["size"] == "L"


class TestUserTrackRequest:
    """Tests for UserTrackRequest model."""

    def test_empty_request(self) -> None:
        req = UserTrackRequest()
        assert req.attributes == []
        assert req.events == []
        assert req.purchases == []

    def test_with_attributes(self) -> None:
        attrs = [UserAttributes(external_id="u1")]
        req = UserTrackRequest(attributes=attrs)
        assert len(req.attributes) == 1

    def test_model_dump_for_api_only_includes_nonempty(self) -> None:
        attrs = [UserAttributes(external_id="u1")]
        req = UserTrackRequest(attributes=attrs)
        dumped = req.model_dump_for_api()
        assert "attributes" in dumped
        assert "events" not in dumped
        assert "purchases" not in dumped

    def test_model_dump_for_api_with_all_types(self) -> None:
        now = datetime.now(timezone.utc)
        req = UserTrackRequest(
            attributes=[UserAttributes(external_id="u1")],
            events=[Event(external_id="u1", name="e", time=now)],
            purchases=[
                Purchase(external_id="u1", product_id="p", price=1.0, time=now)
            ],
        )
        dumped = req.model_dump_for_api()
        assert len(dumped["attributes"]) == 1
        assert len(dumped["events"]) == 1
        assert len(dumped["purchases"]) == 1


class TestUserTrackResponse:
    """Tests for UserTrackResponse model."""

    def test_success_response(self) -> None:
        resp = UserTrackResponse(
            message="success",
            attributes_processed=5,
            events_processed=3,
            purchases_processed=1,
        )
        assert resp.ok is True
        assert resp.attributes_processed == 5

    def test_failed_response(self) -> None:
        resp = UserTrackResponse(message="error")
        assert resp.ok is False

    def test_errors_default_empty(self) -> None:
        resp = UserTrackResponse(message="success")
        assert resp.errors == []

    def test_extra_fields_allowed(self) -> None:
        resp = UserTrackResponse.model_validate(
            {"message": "success", "unknown_field": "val"}
        )
        assert resp.ok is True


class TestUserDeleteRequest:
    """Tests for UserDeleteRequest model."""

    def test_with_external_ids(self) -> None:
        req = UserDeleteRequest(external_ids=["u1", "u2"])
        assert len(req.external_ids) == 2

    def test_with_braze_ids(self) -> None:
        req = UserDeleteRequest(braze_ids=["b1"])
        assert req.braze_ids == ["b1"]

    def test_requires_at_least_one_list(self) -> None:
        with pytest.raises(ValidationError, match="At least one identifier"):
            UserDeleteRequest()

    def test_empty_lists_fail(self) -> None:
        with pytest.raises(ValidationError, match="At least one identifier"):
            UserDeleteRequest(external_ids=[], braze_ids=[])


class TestUserIdentifyRequest:
    """Tests for UserIdentifyRequest model."""

    def test_valid_request(self) -> None:
        alias = UserAlias(alias_name="a", alias_label="l")
        identify = IdentifyUser(external_id="u1", user_alias=alias)
        req = UserIdentifyRequest(aliases_to_identify=[identify])
        assert len(req.aliases_to_identify) == 1


class TestUserAliasModels:
    """Tests for UserAliasEntry and UserAliasRequest."""

    def test_user_alias_entry(self) -> None:
        entry = UserAliasEntry(
            external_id="u1",
            alias_name="my-alias",
            alias_label="my-label",
        )
        assert entry.external_id == "u1"
        assert entry.alias_name == "my-alias"

    def test_user_alias_request(self) -> None:
        entry = UserAliasEntry(
            external_id="u1",
            alias_name="a",
            alias_label="l",
        )
        req = UserAliasRequest(user_aliases=[entry])
        assert len(req.user_aliases) == 1
