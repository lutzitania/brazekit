# Getting Started

## Installation

Install brazekit from PyPI:

```bash
pip install brazekit
```

brazekit requires Python 3.10 or later. It depends on [pydantic](https://docs.pydantic.dev/) v2 and [httpx](https://www.python-httpx.org/).

## Configuration

Every client needs a `BrazeConfig` object. You must provide your REST API key and either a Braze instance or a custom base URL.

### Using a Braze instance

The `Instance` enum covers all standard Braze clusters:

```python
from brazekit import BrazeConfig, Instance

config = BrazeConfig(
    api_key="your-rest-api-key",
    instance=Instance.US_01,
)
```

Available instances: `US_01` through `US_08`, `EU_01`, and `EU_02`.

### Using a custom base URL

If you need to point at a proxy or a non-standard endpoint:

```python
from brazekit import BrazeConfig

config = BrazeConfig(
    api_key="your-rest-api-key",
    base_url="https://braze-proxy.internal.example.com",
)
```

### Configuration options

| Parameter | Type | Default | Description |
|---|---|---|---|
| `api_key` | `str` | (required) | Your Braze REST API key |
| `instance` | `Instance` | `None` | Braze cluster identifier |
| `base_url` | `str` | `None` | Custom REST API base URL |
| `timeout` | `float` | `30.0` | HTTP request timeout in seconds |
| `max_retries` | `int` | `3` | Maximum retry attempts for transient errors |
| `backoff_factor` | `float` | `0.5` | Base delay multiplier for exponential backoff |

You must provide at least one of `instance` or `base_url`. If both are given, `base_url` takes precedence.

## Creating a Client

```python
from brazekit import BrazeClient, BrazeConfig, Instance

config = BrazeConfig(api_key="your-rest-api-key", instance=Instance.US_01)
client = BrazeClient(config)
```

The client can also be used as a context manager, which closes the underlying HTTP connection when done:

```python
with BrazeClient(config) as client:
    response = client.users.track(attributes=[...])
# HTTP connection is closed here
```

## Your First API Call

Track a user attribute:

```python
from brazekit import BrazeClient, BrazeConfig, Instance, UserAttributes

config = BrazeConfig(api_key="your-rest-api-key", instance=Instance.US_01)

with BrazeClient(config) as client:
    response = client.users.track(
        attributes=[
            UserAttributes(
                external_id="user-123",
                email="jane@example.com",
                first_name="Jane",
                last_name="Doe",
                custom_attributes={"signup_source": "web", "plan": "premium"},
            )
        ]
    )

    if response.ok:
        print(f"Processed {response.attributes_processed} attributes")
    else:
        print(f"Errors: {response.errors}")
```

## Error Handling

brazekit raises typed exceptions so you can handle different failure modes:

```python
from brazekit import (
    BrazeClient,
    BrazeConfig,
    BrazeAPIError,
    BrazeRateLimitError,
    BrazeValidationError,
    Instance,
    UserAttributes,
)

config = BrazeConfig(api_key="your-rest-api-key", instance=Instance.US_01)

with BrazeClient(config) as client:
    try:
        response = client.users.track(
            attributes=[
                UserAttributes(external_id="user-123", email="jane@example.com")
            ]
        )
    except BrazeRateLimitError as exc:
        print(f"Rate limited. Retry after {exc.retry_after} seconds.")
    except BrazeAPIError as exc:
        print(f"API error {exc.status_code}: {exc}")
    except BrazeValidationError as exc:
        print(f"Validation error: {exc}")
```

The exception hierarchy:

- `BrazeError` -- base exception for all brazekit errors
  - `BrazeAPIError` -- HTTP error from the Braze API (has `status_code`, `response_body`, `errors`)
    - `BrazeRateLimitError` -- 429 rate limit error (has `retry_after`)
  - `BrazeValidationError` -- local validation failure before sending a request

Note that the built-in retry policy automatically retries 429 and 5xx errors with backoff, so in practice `BrazeRateLimitError` is only raised after all retries are exhausted. See [Batch Operations & Rate Limits](batch-and-rate-limits.md) for details.

## Next Steps

- [User Data](user-data.md) -- tracking attributes, events, and purchases
- [Messaging](messaging.md) -- sending messages and triggering campaigns
- [Async Usage](async.md) -- using the async client
- [Testing](testing.md) -- writing tests for your Braze integration
