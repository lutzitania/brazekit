# Messaging

The `client.messaging` endpoint group handles sending messages directly and triggering API campaigns and Canvases.

## Direct Message Sends

Send a transactional message to specific users:

### Email

```python
from brazekit import BrazeClient, BrazeConfig, Instance, Messages, EmailMessage

config = BrazeConfig(api_key="your-api-key", instance=Instance.US_01)

with BrazeClient(config) as client:
    response = client.messaging.send(
        messages=Messages(
            email=EmailMessage(
                app_id="your-app-id",
                subject="Welcome to our platform",
                from_="noreply@example.com",
                body="<html><body><h1>Welcome!</h1><p>Thanks for signing up.</p></body></html>",
                plaintext_body="Welcome! Thanks for signing up.",
            )
        ),
        external_user_ids=["user-123", "user-456"],
    )

    print(response.ok)  # True
    print(response.dispatch_id)  # "abc123..."
```

### Push Notifications

Send push notifications to Apple and Android devices:

```python
from brazekit import (
    BrazeClient, BrazeConfig, Instance,
    Messages, ApplePush, AndroidPush,
)

config = BrazeConfig(api_key="your-api-key", instance=Instance.US_01)

with BrazeClient(config) as client:
    response = client.messaging.send(
        messages=Messages(
            apple_push=ApplePush(
                alert="Your order has shipped!",
                sound="default",
                badge=1,
                extra={"order_id": "ORD-789"},
            ),
            android_push=AndroidPush(
                alert="Your order has shipped!",
                title="Order Update",
                extra={"order_id": "ORD-789"},
            ),
        ),
        external_user_ids=["user-123"],
    )

    print(response.ok)  # True
```

### Content Cards

```python
from brazekit import BrazeClient, BrazeConfig, Instance, Messages, ContentCard

config = BrazeConfig(api_key="your-api-key", instance=Instance.US_01)

with BrazeClient(config) as client:
    response = client.messaging.send(
        messages=Messages(
            content_card=ContentCard(
                title="New Feature Available",
                description="Check out our latest update.",
                image_url="https://example.com/image.png",
                url="https://example.com/feature",
                extras={"feature_id": "feat-001"},
            )
        ),
        external_user_ids=["user-123"],
    )
```

### Webhooks

```python
from brazekit import BrazeClient, BrazeConfig, Instance, Messages, WebhookMessage

config = BrazeConfig(api_key="your-api-key", instance=Instance.US_01)

with BrazeClient(config) as client:
    response = client.messaging.send(
        messages=Messages(
            webhook=WebhookMessage(
                url="https://hooks.example.com/braze",
                method="POST",
                body='{"user_id": "user-123", "action": "welcome"}',
                headers={"X-Webhook-Secret": "your-secret"},
                content_type="application/json",
            )
        ),
        external_user_ids=["user-123"],
    )
```

### Broadcast Messages

To send to an entire segment rather than specific user IDs:

```python
from brazekit import BrazeClient, BrazeConfig, Instance, Messages, EmailMessage

config = BrazeConfig(api_key="your-api-key", instance=Instance.US_01)

with BrazeClient(config) as client:
    response = client.messaging.send(
        messages=Messages(
            email=EmailMessage(
                app_id="your-app-id",
                subject="Monthly Newsletter",
                from_="newsletter@example.com",
                body="<html><body><h1>March Newsletter</h1></body></html>",
            )
        ),
        segment_id="segment-abc-123",
        broadcast=True,
    )
```

## Campaign Triggers

Trigger an API-triggered campaign:

```python
from brazekit import BrazeClient, BrazeConfig, Instance, Recipient

config = BrazeConfig(api_key="your-api-key", instance=Instance.US_01)

with BrazeClient(config) as client:
    response = client.messaging.trigger_campaign(
        campaign_id="campaign-abc-123",
        recipients=[
            Recipient(
                external_user_id="user-123",
                trigger_properties={
                    "order_id": "ORD-789",
                    "item_name": "Blue Widget",
                    "delivery_date": "2026-03-15",
                },
            ),
            Recipient(
                external_user_id="user-456",
                trigger_properties={
                    "order_id": "ORD-790",
                    "item_name": "Red Widget",
                    "delivery_date": "2026-03-16",
                },
            ),
        ],
    )

    print(response.ok)  # True
```

### Campaign broadcast

To trigger a campaign for all users in its configured segment:

```python
response = client.messaging.trigger_campaign(
    campaign_id="campaign-abc-123",
    broadcast=True,
    trigger_properties={
        "promo_code": "SPRING2026",
        "discount_pct": 20,
    },
)
```

## Canvas Triggers

Trigger an API-triggered Canvas:

```python
from brazekit import BrazeClient, BrazeConfig, Instance, Recipient

config = BrazeConfig(api_key="your-api-key", instance=Instance.US_01)

with BrazeClient(config) as client:
    response = client.messaging.trigger_canvas(
        canvas_id="canvas-xyz-789",
        recipients=[
            Recipient(
                external_user_id="user-123",
                trigger_properties={
                    "signup_date": "2026-03-01",
                },
            )
        ],
        canvas_entry_properties={
            "source": "api",
            "campaign_name": "spring_onboarding",
        },
    )

    print(response.ok)  # True
```

### Canvas broadcast

```python
response = client.messaging.trigger_canvas(
    canvas_id="canvas-xyz-789",
    broadcast=True,
    trigger_properties={"season": "spring"},
    canvas_entry_properties={"variant": "A"},
)
```

## Multi-Channel Messages

Send across multiple channels in a single call:

```python
from brazekit import (
    BrazeClient, BrazeConfig, Instance,
    Messages, EmailMessage, ApplePush, AndroidPush,
)

config = BrazeConfig(api_key="your-api-key", instance=Instance.US_01)

with BrazeClient(config) as client:
    response = client.messaging.send(
        messages=Messages(
            email=EmailMessage(
                app_id="your-app-id",
                subject="Order Confirmation",
                from_="orders@example.com",
                body="<html><body><p>Your order is confirmed.</p></body></html>",
            ),
            apple_push=ApplePush(alert="Order confirmed!"),
            android_push=AndroidPush(alert="Order confirmed!", title="Order Update"),
        ),
        external_user_ids=["user-123"],
    )
```

## Response Handling

All messaging methods return a response object with an `ok` property:

```python
response = client.messaging.send(
    messages=Messages(email=EmailMessage(subject="Test", from_="test@example.com")),
    external_user_ids=["user-123"],
)

if response.ok:
    print(f"Sent! Dispatch ID: {response.dispatch_id}")
else:
    print(f"Send failed: {response.errors}")
```

For campaign and Canvas triggers, the response is a `BrazeResponse` with `message` and `ok`:

```python
response = client.messaging.trigger_campaign(campaign_id="abc-123")
if not response.ok:
    print(f"Trigger failed: {response.message}")
```

## Async Usage

All messaging methods are available on the async client. See [Async Usage](async.md) for details.
