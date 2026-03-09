# User Data

The `client.users` endpoint group handles all user data operations: tracking attributes, events, and purchases, plus user identification, aliasing, and deletion.

## Tracking User Attributes

Set profile fields and custom attributes on user profiles:

```python
from brazekit import BrazeClient, BrazeConfig, Instance, UserAttributes

config = BrazeConfig(api_key="your-api-key", instance=Instance.US_01)

with BrazeClient(config) as client:
    response = client.users.track(
        attributes=[
            UserAttributes(
                external_id="user-123",
                email="jane@example.com",
                first_name="Jane",
                last_name="Doe",
                phone="+15551234567",
                country="US",
                language="en",
                time_zone="America/New_York",
                custom_attributes={
                    "plan": "premium",
                    "signup_source": "web",
                    "favorite_colors": ["blue", "green"],
                },
            )
        ]
    )

    print(response.ok)  # True
    print(response.attributes_processed)  # 1
```

### Standard profile fields

`UserAttributes` supports these standard Braze profile fields directly:

- `external_id`, `braze_id`, `user_alias` (at least one required)
- `email`, `first_name`, `last_name`, `phone`
- `gender`, `country`, `city`, `language`, `time_zone`
- `date_of_first_session`, `date_of_last_session`
- `email_subscribe`, `push_subscribe`

### Custom attributes

Pass any custom attributes via the `custom_attributes` dict. These are merged into the top-level payload when sent to Braze:

```python
attrs = UserAttributes(
    external_id="user-456",
    custom_attributes={
        "loyalty_points": 2500,
        "last_order_date": "2026-03-01",
        "preferred_categories": ["electronics", "books"],
    },
)
```

## Tracking Events

Record custom events with optional properties:

```python
from datetime import datetime, timezone
from brazekit import BrazeClient, BrazeConfig, Instance, Event

config = BrazeConfig(api_key="your-api-key", instance=Instance.US_01)

with BrazeClient(config) as client:
    response = client.users.track(
        events=[
            Event(
                external_id="user-123",
                name="completed_onboarding",
                time=datetime.now(timezone.utc),
                properties={
                    "onboarding_version": "v2",
                    "steps_completed": 5,
                },
            ),
            Event(
                external_id="user-123",
                name="viewed_product",
                time=datetime.now(timezone.utc),
                properties={
                    "product_id": "SKU-789",
                    "category": "electronics",
                },
            ),
        ]
    )

    print(response.events_processed)  # 2
```

Each `Event` requires:
- An identifier (`external_id`, `braze_id`, or `user_alias`)
- `name` -- the event name
- `time` -- a `datetime` object (use UTC)

Optionally include `app_id` and `properties`.

## Tracking Purchases

Record purchase events:

```python
from datetime import datetime, timezone
from brazekit import BrazeClient, BrazeConfig, Instance, Purchase

config = BrazeConfig(api_key="your-api-key", instance=Instance.US_01)

with BrazeClient(config) as client:
    response = client.users.track(
        purchases=[
            Purchase(
                external_id="user-123",
                product_id="SKU-789",
                currency="USD",
                price=49.99,
                quantity=2,
                time=datetime.now(timezone.utc),
                properties={
                    "color": "blue",
                    "size": "L",
                    "coupon_code": "SAVE10",
                },
            )
        ]
    )

    print(response.purchases_processed)  # 1
```

Each `Purchase` requires:
- An identifier (`external_id`, `braze_id`, or `user_alias`)
- `product_id` -- your product identifier
- `price` -- the price as a float
- `time` -- a `datetime` object

Optional fields: `currency` (default `"USD"`), `quantity` (default `1`), `app_id`, `properties`.

## Tracking Everything at Once

A single `track()` call can include attributes, events, and purchases together:

```python
from datetime import datetime, timezone
from brazekit import (
    BrazeClient, BrazeConfig, Instance,
    UserAttributes, Event, Purchase,
)

config = BrazeConfig(api_key="your-api-key", instance=Instance.US_01)

with BrazeClient(config) as client:
    response = client.users.track(
        attributes=[
            UserAttributes(external_id="user-123", email="jane@example.com")
        ],
        events=[
            Event(
                external_id="user-123",
                name="purchase_completed",
                time=datetime.now(timezone.utc),
            )
        ],
        purchases=[
            Purchase(
                external_id="user-123",
                product_id="SKU-001",
                price=29.99,
                time=datetime.now(timezone.utc),
            )
        ],
    )

    print(f"Attributes: {response.attributes_processed}")
    print(f"Events: {response.events_processed}")
    print(f"Purchases: {response.purchases_processed}")
```

## User Identification with Aliases

### Creating aliases

Create user aliases to identify users before they have an external ID:

```python
from brazekit import BrazeClient, BrazeConfig, Instance, UserAliasEntry

config = BrazeConfig(api_key="your-api-key", instance=Instance.US_01)

with BrazeClient(config) as client:
    response = client.users.create_aliases(
        user_aliases=[
            UserAliasEntry(
                external_id="user-123",
                alias_name="jane_doe_email",
                alias_label="email",
            )
        ]
    )
    print(response.ok)  # True
```

### Identifying alias-only users

Associate an alias-only user profile with an external ID:

```python
from brazekit import BrazeClient, BrazeConfig, Instance

config = BrazeConfig(api_key="your-api-key", instance=Instance.US_01)

with BrazeClient(config) as client:
    response = client.users.identify(
        aliases_to_identify=[
            {
                "external_id": "user-123",
                "user_alias": {
                    "alias_name": "anon-session-abc",
                    "alias_label": "session",
                },
            }
        ]
    )
    print(response.ok)  # True
```

### Tracking with aliases

You can track data using aliases instead of external IDs:

```python
from brazekit import BrazeClient, BrazeConfig, Instance, UserAlias, UserAttributes

config = BrazeConfig(api_key="your-api-key", instance=Instance.US_01)

with BrazeClient(config) as client:
    response = client.users.track(
        attributes=[
            UserAttributes(
                user_alias=UserAlias(
                    alias_name="anon-session-abc",
                    alias_label="session",
                ),
                email="anonymous@example.com",
            )
        ]
    )
    print(response.ok)  # True
```

## Deleting Users

Delete user profiles by external ID or Braze ID:

```python
from brazekit import BrazeClient, BrazeConfig, Instance

config = BrazeConfig(api_key="your-api-key", instance=Instance.US_01)

with BrazeClient(config) as client:
    response = client.users.delete(
        external_ids=["user-123", "user-456"]
    )
    print(response.ok)  # True
```

You can also delete by Braze ID:

```python
response = client.users.delete(
    braze_ids=["braze-id-abc", "braze-id-def"]
)
```

## Bulk Operations with Automatic Batching

When tracking large numbers of users, use the batch processor to automatically split your data into Braze-compliant chunks (default 75 items per batch):

```python
from brazekit import BrazeClient, BrazeConfig, Instance, UserAttributes

config = BrazeConfig(api_key="your-api-key", instance=Instance.US_01)

with BrazeClient(config) as client:
    # Build a large list of attributes
    attributes = [
        UserAttributes(
            external_id=f"user-{i}",
            custom_attributes={"score": i * 10},
        )
        for i in range(500)
    ]

    # BatchProcessor automatically chunks into groups of 75
    batch = client.batch(max_batch_size=75)
    result = batch.track_users(attributes=attributes)

    print(f"Total processed: {result.total_processed}")
    print(f"Batches sent: {result.batch_count}")  # 7 batches
    print(f"All succeeded: {result.ok}")
```

For more details on batching, see [Batch Operations & Rate Limits](batch-and-rate-limits.md).
