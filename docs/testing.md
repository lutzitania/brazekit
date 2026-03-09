# Testing

brazekit includes testing utilities that make it easy to write unit tests for code that interacts with the Braze API, without making real HTTP calls.

## MockBrazeClient

`MockBrazeClient` is a drop-in replacement for `BrazeClient` that records all API calls and returns success responses:

```python
from brazekit.testing import MockBrazeClient
from brazekit import UserAttributes

client = MockBrazeClient()

# Use it exactly like a real client
response = client.users.track(
    attributes=[
        UserAttributes(external_id="user-123", email="test@example.com")
    ]
)

# Responses return success
assert response.ok
assert response.attributes_processed == 1

# Inspect recorded calls
assert len(client.calls) == 1
assert client.calls[0].endpoint == "/users/track"
assert client.calls[0].method == "POST"
```

### Available mock endpoints

`MockBrazeClient` mocks these endpoint groups:

- `client.users` -- `track()`, `delete()`, `identify()`, `create_aliases()`
- `client.messaging` -- `send()`, `trigger_campaign()`, `trigger_canvas()`
- `client.export` -- `export_users()`, `list_campaigns()`, `list_canvases()`

### Inspecting recorded calls

Every call is recorded as a `RecordedCall` dataclass:

```python
from brazekit.testing import MockBrazeClient, RecordedCall
from brazekit import UserAttributes

client = MockBrazeClient()
client.users.track(
    attributes=[UserAttributes(external_id="user-123", email="test@example.com")]
)

call = client.calls[0]
print(call.endpoint)  # "/users/track"
print(call.method)    # "POST"
print(call.kwargs)    # {"attributes": [UserAttributes(...)]}
```

### Resetting recorded calls

Clear recorded calls between tests:

```python
client = MockBrazeClient()

client.users.track(attributes=[...])
assert len(client.calls) == 1

client.reset()
assert len(client.calls) == 0
```

### Context manager support

`MockBrazeClient` supports the context manager protocol for API compatibility:

```python
with MockBrazeClient() as client:
    client.users.track(attributes=[...])
    assert len(client.calls) == 1
```

## Factory Functions

brazekit provides factory functions that generate model instances with sensible defaults, making test setup concise:

### make_user_attributes

```python
from brazekit.testing import make_user_attributes

# Minimal -- generates a random external_id and email
attrs = make_user_attributes()
print(attrs.external_id)  # "test-user-a1b2c3d4"
print(attrs.email)        # "test-user-a1b2c3d4@example.com"

# With overrides
attrs = make_user_attributes(
    external_id="user-123",
    email="jane@example.com",
    first_name="Jane",
)
```

### make_event

```python
from brazekit.testing import make_event

# Minimal -- random external_id, current UTC time
event = make_event()
print(event.name)  # "test_event"

# With overrides
event = make_event(
    external_id="user-123",
    name="purchase_completed",
    properties={"item": "widget"},
)
```

### make_purchase

```python
from brazekit.testing import make_purchase

# Minimal -- random external_id, $9.99 USD, current UTC time
purchase = make_purchase()
print(purchase.product_id)  # "test_product"
print(purchase.price)       # 9.99

# With overrides
purchase = make_purchase(
    external_id="user-123",
    product_id="SKU-789",
    price=49.99,
    currency="EUR",
    properties={"color": "blue"},
)
```

### make_user_alias

```python
from brazekit.testing import make_user_alias

# Minimal -- random alias_name, label "default"
alias = make_user_alias()

# With overrides
alias = make_user_alias(alias_name="jane_email", alias_label="email")
```

### make_user_alias_entry

```python
from brazekit.testing import make_user_alias_entry

# Minimal -- random external_id and alias_name
entry = make_user_alias_entry()

# With overrides
entry = make_user_alias_entry(
    external_id="user-123",
    alias_name="jane_email",
    alias_label="email",
)
```

## Pytest Fixtures

Here is a recommended pytest fixture setup:

```python
# conftest.py
import pytest
from brazekit.testing import MockBrazeClient


@pytest.fixture
def braze_client():
    """Provide a fresh MockBrazeClient for each test."""
    client = MockBrazeClient()
    yield client
    client.reset()
```

Use it in tests:

```python
# test_user_service.py
from brazekit import UserAttributes
from brazekit.testing import make_user_attributes


def test_onboard_user(braze_client):
    # Arrange
    attrs = make_user_attributes(
        external_id="user-123",
        email="jane@example.com",
        first_name="Jane",
    )

    # Act
    response = braze_client.users.track(attributes=[attrs])

    # Assert
    assert response.ok
    assert response.attributes_processed == 1
    assert len(braze_client.calls) == 1
    assert braze_client.calls[0].endpoint == "/users/track"
```

## Example Test Patterns

### Testing a service that uses BrazeClient

```python
# services/user_service.py
from brazekit import BrazeClient, UserAttributes


class UserService:
    def __init__(self, braze: BrazeClient):
        self._braze = braze

    def onboard_user(self, user_id: str, email: str, name: str) -> bool:
        response = self._braze.users.track(
            attributes=[
                UserAttributes(
                    external_id=user_id,
                    email=email,
                    first_name=name,
                    custom_attributes={"onboarded": True},
                )
            ]
        )
        return response.ok
```

```python
# tests/test_user_service.py
from brazekit.testing import MockBrazeClient
from services.user_service import UserService


def test_onboard_user_tracks_attributes():
    client = MockBrazeClient()
    service = UserService(braze=client)

    result = service.onboard_user("user-123", "jane@example.com", "Jane")

    assert result is True
    assert len(client.calls) == 1

    call = client.calls[0]
    assert call.endpoint == "/users/track"
    attrs = call.kwargs["attributes"]
    assert len(attrs) == 1
    assert attrs[0].external_id == "user-123"
    assert attrs[0].email == "jane@example.com"
    assert attrs[0].custom_attributes == {"onboarded": True}
```

### Testing campaign triggers

```python
from brazekit import Recipient
from brazekit.testing import MockBrazeClient


def test_trigger_welcome_campaign():
    client = MockBrazeClient()

    response = client.messaging.trigger_campaign(
        campaign_id="welcome-campaign-001",
        recipients=[
            Recipient(
                external_user_id="user-123",
                trigger_properties={"first_name": "Jane"},
            )
        ],
    )

    assert response.ok
    assert len(client.calls) == 1
    assert client.calls[0].endpoint == "/campaigns/trigger/send"
    assert client.calls[0].kwargs["campaign_id"] == "welcome-campaign-001"
```

### Testing multiple API calls

```python
from brazekit.testing import MockBrazeClient, make_user_attributes, make_event


def test_full_user_lifecycle():
    client = MockBrazeClient()

    # Create user
    client.users.track(
        attributes=[make_user_attributes(external_id="user-123")]
    )

    # Track event
    client.users.track(
        events=[make_event(external_id="user-123", name="activated")]
    )

    # Delete user
    client.users.delete(external_ids=["user-123"])

    # Verify all calls
    assert len(client.calls) == 3
    assert client.calls[0].endpoint == "/users/track"
    assert client.calls[1].endpoint == "/users/track"
    assert client.calls[2].endpoint == "/users/delete"
```

### Testing with dependency injection

If your application uses dependency injection, type your dependency as the protocol rather than the concrete class:

```python
# app.py
from brazekit import BrazeClient, BrazeConfig, Instance, UserAttributes


def create_braze_client() -> BrazeClient:
    config = BrazeConfig(api_key="real-key", instance=Instance.US_01)
    return BrazeClient(config)


def update_user_email(braze, user_id: str, new_email: str) -> bool:
    response = braze.users.track(
        attributes=[
            UserAttributes(external_id=user_id, email=new_email)
        ]
    )
    return response.ok
```

```python
# test_app.py
from brazekit.testing import MockBrazeClient
from app import update_user_email


def test_update_user_email():
    mock_client = MockBrazeClient()
    result = update_user_email(mock_client, "user-123", "new@example.com")

    assert result is True
    assert len(mock_client.calls) == 1
    attrs = mock_client.calls[0].kwargs["attributes"]
    assert attrs[0].email == "new@example.com"
```

## Asserting on Call Arguments

`RecordedCall.kwargs` contains the keyword arguments passed to the mock method. Use this to verify the exact data sent:

```python
from brazekit.testing import MockBrazeClient
from brazekit import Messages, EmailMessage

client = MockBrazeClient()
client.messaging.send(
    messages=Messages(
        email=EmailMessage(subject="Test", from_="test@example.com")
    ),
    external_user_ids=["user-123"],
)

call = client.calls[0]
assert call.kwargs["external_user_ids"] == ["user-123"]
assert call.kwargs["messages"].email.subject == "Test"
```
