"""Tests for brazekit.models.messaging — message models validation."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from brazekit.models.common import UserAlias
from brazekit.models.messaging import (
    AndroidPush,
    ApplePush,
    CampaignTriggerSendRequest,
    CanvasTriggerSendRequest,
    ContentCard,
    EmailMessage,
    MessageSendRequest,
    MessageSendResponse,
    Messages,
    Recipient,
    WebhookMessage,
)


class TestApplePush:
    """Tests for ApplePush model."""

    def test_minimal(self) -> None:
        push = ApplePush()
        assert push.alert is None
        assert push.badge is None
        assert push.sound is None
        assert push.extra == {}

    def test_with_alert_string(self) -> None:
        push = ApplePush(alert="Hello!")
        assert push.alert == "Hello!"

    def test_with_alert_dict(self) -> None:
        push = ApplePush(alert={"title": "Hi", "body": "World"})
        assert push.alert["title"] == "Hi"  # type: ignore[index]

    def test_with_badge_and_sound(self) -> None:
        push = ApplePush(badge=3, sound="default")
        assert push.badge == 3
        assert push.sound == "default"

    def test_extra_fields(self) -> None:
        push = ApplePush(extra={"key": "value"})
        assert push.extra["key"] == "value"

    def test_allows_extra_model_fields(self) -> None:
        push = ApplePush.model_validate({"alert": "Hi", "custom_key": "custom_val"})
        assert push.alert == "Hi"


class TestAndroidPush:
    """Tests for AndroidPush model."""

    def test_minimal(self) -> None:
        push = AndroidPush()
        assert push.alert is None
        assert push.title is None

    def test_with_values(self) -> None:
        push = AndroidPush(alert="Message", title="Title")
        assert push.alert == "Message"
        assert push.title == "Title"

    def test_extra_dict(self) -> None:
        push = AndroidPush(extra={"data": "payload"})
        assert push.extra["data"] == "payload"


class TestEmailMessage:
    """Tests for EmailMessage model."""

    def test_minimal(self) -> None:
        email = EmailMessage()
        assert email.subject is None
        assert email.body is None

    def test_with_fields(self) -> None:
        email = EmailMessage(
            subject="Welcome",
            body="<h1>Hi</h1>",
            plaintext_body="Hi",
            preheader="Welcome to our service",
        )
        assert email.subject == "Welcome"
        assert email.body == "<h1>Hi</h1>"
        assert email.plaintext_body == "Hi"

    def test_from_alias(self) -> None:
        """The 'from' field uses alias since 'from' is a Python keyword."""
        email = EmailMessage.model_validate({"from": "sender@test.com"})
        assert email.from_ == "sender@test.com"

    def test_email_template_id(self) -> None:
        email = EmailMessage(email_template_id="tmpl-123")
        assert email.email_template_id == "tmpl-123"

    def test_reply_to(self) -> None:
        email = EmailMessage(reply_to="reply@test.com")
        assert email.reply_to == "reply@test.com"


class TestWebhookMessage:
    """Tests for WebhookMessage model."""

    def test_requires_url(self) -> None:
        with pytest.raises(ValidationError):
            WebhookMessage()  # type: ignore[call-arg]

    def test_valid_webhook(self) -> None:
        wh = WebhookMessage(url="https://hook.example.com/api")
        assert wh.url == "https://hook.example.com/api"
        assert wh.method == "POST"
        assert wh.content_type == "application/json"

    def test_custom_method(self) -> None:
        wh = WebhookMessage(url="https://x.com", method="PUT")
        assert wh.method == "PUT"

    def test_headers(self) -> None:
        wh = WebhookMessage(url="https://x.com", headers={"X-Token": "abc"})
        assert wh.headers["X-Token"] == "abc"

    def test_body(self) -> None:
        wh = WebhookMessage(url="https://x.com", body='{"key": "val"}')
        assert wh.body == '{"key": "val"}'


class TestContentCard:
    """Tests for ContentCard model."""

    def test_minimal(self) -> None:
        cc = ContentCard()
        assert cc.title is None
        assert cc.extras == {}

    def test_with_fields(self) -> None:
        cc = ContentCard(
            title="Promo",
            description="50% off",
            image_url="https://img.com/pic.png",
            url="https://store.com",
        )
        assert cc.title == "Promo"
        assert cc.description == "50% off"

    def test_extras(self) -> None:
        cc = ContentCard(extras={"campaign": "summer"})
        assert cc.extras["campaign"] == "summer"


class TestMessages:
    """Tests for Messages container model."""

    def test_empty_messages(self) -> None:
        msgs = Messages()
        assert msgs.apple_push is None
        assert msgs.android_push is None
        assert msgs.email is None
        assert msgs.webhook is None
        assert msgs.content_card is None

    def test_with_apple_push(self) -> None:
        msgs = Messages(apple_push=ApplePush(alert="Hello"))
        assert msgs.apple_push is not None
        assert msgs.apple_push.alert == "Hello"

    def test_with_multiple_channels(self) -> None:
        msgs = Messages(
            apple_push=ApplePush(alert="Push"),
            email=EmailMessage(subject="Email"),
        )
        assert msgs.apple_push is not None
        assert msgs.email is not None


class TestRecipient:
    """Tests for Recipient model."""

    def test_with_external_user_id(self) -> None:
        r = Recipient(external_user_id="u1")
        assert r.external_user_id == "u1"

    def test_with_user_alias(self) -> None:
        alias = UserAlias(alias_name="a", alias_label="l")
        r = Recipient(user_alias=alias)
        assert r.user_alias == alias

    def test_trigger_properties(self) -> None:
        r = Recipient(
            external_user_id="u1",
            trigger_properties={"discount": 10},
        )
        assert r.trigger_properties["discount"] == 10

    def test_default_trigger_properties_empty(self) -> None:
        r = Recipient(external_user_id="u1")
        assert r.trigger_properties == {}


class TestMessageSendRequest:
    """Tests for MessageSendRequest model."""

    def test_minimal(self) -> None:
        req = MessageSendRequest()
        assert req.external_user_ids == []
        assert req.broadcast is False

    def test_with_user_ids(self) -> None:
        req = MessageSendRequest(external_user_ids=["u1", "u2"])
        assert len(req.external_user_ids) == 2

    def test_with_segment(self) -> None:
        req = MessageSendRequest(segment_id="seg-123", broadcast=True)
        assert req.segment_id == "seg-123"
        assert req.broadcast is True

    def test_with_messages(self) -> None:
        msgs = Messages(apple_push=ApplePush(alert="Hello"))
        req = MessageSendRequest(
            external_user_ids=["u1"],
            messages=msgs,
        )
        assert req.messages.apple_push is not None


class TestMessageSendResponse:
    """Tests for MessageSendResponse model."""

    def test_success(self) -> None:
        resp = MessageSendResponse(message="success", dispatch_id="d-123")
        assert resp.ok is True
        assert resp.dispatch_id == "d-123"

    def test_failure(self) -> None:
        resp = MessageSendResponse(message="error", errors=[{"type": "invalid"}])
        assert resp.ok is False
        assert len(resp.errors) == 1

    def test_extra_fields_allowed(self) -> None:
        resp = MessageSendResponse.model_validate(
            {"message": "success", "extra_key": "val"}
        )
        assert resp.ok is True


class TestCampaignTriggerSendRequest:
    """Tests for CampaignTriggerSendRequest model."""

    def test_requires_campaign_id(self) -> None:
        with pytest.raises(ValidationError):
            CampaignTriggerSendRequest()  # type: ignore[call-arg]

    def test_valid_request(self) -> None:
        req = CampaignTriggerSendRequest(campaign_id="camp-1")
        assert req.campaign_id == "camp-1"
        assert req.recipients == []
        assert req.broadcast is False

    def test_with_recipients(self) -> None:
        req = CampaignTriggerSendRequest(
            campaign_id="camp-1",
            recipients=[Recipient(external_user_id="u1")],
        )
        assert len(req.recipients) == 1

    def test_with_trigger_properties(self) -> None:
        req = CampaignTriggerSendRequest(
            campaign_id="camp-1",
            trigger_properties={"promo_code": "SAVE10"},
        )
        assert req.trigger_properties["promo_code"] == "SAVE10"


class TestCanvasTriggerSendRequest:
    """Tests for CanvasTriggerSendRequest model."""

    def test_requires_canvas_id(self) -> None:
        with pytest.raises(ValidationError):
            CanvasTriggerSendRequest()  # type: ignore[call-arg]

    def test_valid_request(self) -> None:
        req = CanvasTriggerSendRequest(canvas_id="cvs-1")
        assert req.canvas_id == "cvs-1"
        assert req.canvas_entry_properties == {}

    def test_with_canvas_entry_properties(self) -> None:
        req = CanvasTriggerSendRequest(
            canvas_id="cvs-1",
            canvas_entry_properties={"step": "onboarding"},
        )
        assert req.canvas_entry_properties["step"] == "onboarding"
