# API Reference

Complete reference for all public classes, methods, and types in brazekit.

## Clients

### BrazeClient

Synchronous client for the Braze REST API.

```python
from brazekit import BrazeClient, BrazeConfig, Instance

config = BrazeConfig(api_key="your-key", instance=Instance.US_01)
client = BrazeClient(config)
```

**Constructor:**

| Parameter | Type | Description |
|---|---|---|
| `config` | `BrazeConfig` | Client configuration |

**Properties:**

| Property | Type | Description |
|---|---|---|
| `users` | `UserDataEndpoint` | User data operations |
| `messaging` | `MessagingEndpoint` | Messaging operations |
| `export` | `ExportEndpoint` | Data export operations |
| `templates` | `TemplatesEndpoint` | Email template operations |
| `email` | `EmailEndpoint` | Email management operations |
| `subscriptions` | `SubscriptionsEndpoint` | Subscription group operations |

**Methods:**

| Method | Returns | Description |
|---|---|---|
| `batch(max_batch_size=75)` | `BatchProcessor` | Create a batch processor for bulk operations |
| `close()` | `None` | Close the HTTP connection |

Supports context manager protocol (`with BrazeClient(config) as client:`).

---

### AsyncBrazeClient

Asynchronous client for the Braze REST API. Same interface as `BrazeClient` with `async` methods.

```python
from brazekit import AsyncBrazeClient, BrazeConfig, Instance

config = BrazeConfig(api_key="your-key", instance=Instance.US_01)
async with AsyncBrazeClient(config) as client:
    response = await client.users.track(attributes=[...])
```

**Properties:**

| Property | Type | Description |
|---|---|---|
| `users` | `AsyncUserDataEndpoint` | User data operations |
| `messaging` | `AsyncMessagingEndpoint` | Messaging operations |
| `export` | `AsyncExportEndpoint` | Data export operations |
| `templates` | `AsyncTemplatesEndpoint` | Email template operations |
| `email` | `AsyncEmailEndpoint` | Email management operations |
| `subscriptions` | `AsyncSubscriptionsEndpoint` | Subscription group operations |

**Methods:**

| Method | Returns | Description |
|---|---|---|
| `batch(max_batch_size=75)` | `AsyncBatchProcessor` | Create an async batch processor |
| `close()` | `None` | Close the HTTP connection (async) |

Supports async context manager protocol (`async with AsyncBrazeClient(config) as client:`).

---

## Configuration

### BrazeConfig

```python
from brazekit import BrazeConfig, Instance

config = BrazeConfig(
    api_key="your-key",
    instance=Instance.US_01,
    timeout=30.0,
    max_retries=3,
    backoff_factor=0.5,
)
```

| Field | Type | Default | Description |
|---|---|---|---|
| `api_key` | `str` | (required) | Braze REST API key |
| `instance` | `Instance \| None` | `None` | Braze cluster identifier |
| `base_url` | `str \| None` | `None` | Custom base URL (overrides instance) |
| `timeout` | `float` | `30.0` | HTTP timeout in seconds |
| `max_retries` | `int` | `3` | Maximum retry attempts |
| `backoff_factor` | `float` | `0.5` | Exponential backoff base multiplier |

At least one of `instance` or `base_url` must be provided.

**Methods:**

| Method | Returns | Description |
|---|---|---|
| `get_base_url()` | `str` | Resolved base URL (never None after validation) |

### Instance

Enum of Braze cluster identifiers.

| Value | REST API URL |
|---|---|
| `Instance.US_01` | `https://rest.iad-01.braze.com` |
| `Instance.US_02` | `https://rest.iad-02.braze.com` |
| `Instance.US_03` | `https://rest.iad-03.braze.com` |
| `Instance.US_04` | `https://rest.iad-04.braze.com` |
| `Instance.US_05` | `https://rest.iad-05.braze.com` |
| `Instance.US_06` | `https://rest.iad-06.braze.com` |
| `Instance.US_07` | `https://rest.iad-07.braze.com` |
| `Instance.US_08` | `https://rest.iad-08.braze.com` |
| `Instance.EU_01` | `https://rest.fra-01.braze.eu` |
| `Instance.EU_02` | `https://rest.fra-02.braze.eu` |

**Properties:**

| Property | Type | Description |
|---|---|---|
| `base_url` | `str` | REST API base URL for this instance |

---

## User Data Models

### UserAttributes

Attributes payload for `/users/track`.

| Field | Type | Default | Description |
|---|---|---|---|
| `external_id` | `str \| None` | `None` | External user ID |
| `braze_id` | `str \| None` | `None` | Braze internal ID |
| `user_alias` | `UserAlias \| None` | `None` | User alias |
| `email` | `str \| None` | `None` | Email address |
| `first_name` | `str \| None` | `None` | First name |
| `last_name` | `str \| None` | `None` | Last name |
| `phone` | `str \| None` | `None` | Phone number |
| `gender` | `str \| None` | `None` | Gender |
| `country` | `str \| None` | `None` | Country code |
| `city` | `str \| None` | `None` | City |
| `language` | `str \| None` | `None` | Language code |
| `time_zone` | `str \| None` | `None` | IANA time zone |
| `date_of_first_session` | `datetime \| None` | `None` | First session timestamp |
| `date_of_last_session` | `datetime \| None` | `None` | Last session timestamp |
| `email_subscribe` | `str \| None` | `None` | Email subscription state |
| `push_subscribe` | `str \| None` | `None` | Push subscription state |
| `custom_attributes` | `dict[str, Any]` | `{}` | Custom attribute key-value pairs |

At least one of `external_id`, `braze_id`, or `user_alias` is required.

**Methods:**

| Method | Returns | Description |
|---|---|---|
| `model_dump_for_api()` | `dict` | Serialize for API, merging custom_attributes into top level |

### Event

Event payload for `/users/track`.

| Field | Type | Default | Description |
|---|---|---|---|
| `external_id` | `str \| None` | `None` | External user ID |
| `braze_id` | `str \| None` | `None` | Braze internal ID |
| `user_alias` | `UserAlias \| None` | `None` | User alias |
| `app_id` | `str \| None` | `None` | App identifier |
| `name` | `str` | (required) | Event name |
| `time` | `datetime` | (required) | Event timestamp |
| `properties` | `dict[str, Any]` | `{}` | Event properties |

At least one of `external_id`, `braze_id`, or `user_alias` is required.

### Purchase

Purchase payload for `/users/track`.

| Field | Type | Default | Description |
|---|---|---|---|
| `external_id` | `str \| None` | `None` | External user ID |
| `braze_id` | `str \| None` | `None` | Braze internal ID |
| `user_alias` | `UserAlias \| None` | `None` | User alias |
| `app_id` | `str \| None` | `None` | App identifier |
| `product_id` | `str` | (required) | Product identifier |
| `currency` | `str` | `"USD"` | ISO 4217 currency code |
| `price` | `float` | (required) | Price |
| `quantity` | `int` | `1` | Quantity purchased |
| `time` | `datetime` | (required) | Purchase timestamp |
| `properties` | `dict[str, Any]` | `{}` | Purchase properties |

At least one of `external_id`, `braze_id`, or `user_alias` is required.

### UserTrackResponse

Response from `POST /users/track`.

| Field | Type | Description |
|---|---|---|
| `message` | `str` | Status message |
| `attributes_processed` | `int \| None` | Number of attributes processed |
| `events_processed` | `int \| None` | Number of events processed |
| `purchases_processed` | `int \| None` | Number of purchases processed |
| `errors` | `list[dict]` | List of error details |
| `ok` | `bool` | `True` if `message == "success"` |

### UserDeleteRequest

Request body for `POST /users/delete`.

| Field | Type | Default | Description |
|---|---|---|---|
| `external_ids` | `list[str]` | `[]` | External IDs to delete |
| `braze_ids` | `list[str]` | `[]` | Braze IDs to delete |
| `user_aliases` | `list[UserAlias]` | `[]` | User aliases to delete |

At least one list must be non-empty.

### UserAliasEntry

A single alias to create via `/users/alias/new`.

| Field | Type | Description |
|---|---|---|
| `external_id` | `str` | External ID to associate |
| `alias_name` | `str` | Alias name |
| `alias_label` | `str` | Alias label |

---

## Common Models

### UserAlias

| Field | Type | Description |
|---|---|---|
| `alias_name` | `str` | The alias name |
| `alias_label` | `str` | The alias label |

### BrazeResponse

Standard API response envelope.

| Field | Type | Description |
|---|---|---|
| `message` | `str` | Status message |
| `errors` | `list[ErrorDetail]` | List of errors |
| `ok` | `bool` | `True` if `message == "success"` |

### ErrorDetail

| Field | Type | Description |
|---|---|---|
| `type` | `str \| None` | Error type |
| `input_array` | `str \| None` | Which input array caused the error |
| `index` | `int \| None` | Index in the input array |
| `message` | `str` | Error message |

### Identifier

Flexible user identifier.

| Field | Type | Description |
|---|---|---|
| `external_id` | `str \| None` | External ID |
| `braze_id` | `str \| None` | Braze ID |
| `user_alias` | `UserAlias \| None` | User alias |

---

## Messaging Models

### Messages

Container for message content across channels.

| Field | Type | Description |
|---|---|---|
| `apple_push` | `ApplePush \| None` | Apple push content |
| `android_push` | `AndroidPush \| None` | Android push content |
| `email` | `EmailMessage \| None` | Email content |
| `webhook` | `WebhookMessage \| None` | Webhook content |
| `content_card` | `ContentCard \| None` | Content card content |

### ApplePush

| Field | Type | Default | Description |
|---|---|---|---|
| `alert` | `str \| dict \| None` | `None` | Alert text or structured alert |
| `badge` | `int \| None` | `None` | Badge count |
| `sound` | `str \| None` | `None` | Sound name |
| `extra` | `dict[str, Any]` | `{}` | Extra key-value pairs |

### AndroidPush

| Field | Type | Default | Description |
|---|---|---|---|
| `alert` | `str \| None` | `None` | Alert text |
| `title` | `str \| None` | `None` | Notification title |
| `extra` | `dict[str, Any]` | `{}` | Extra key-value pairs |

### EmailMessage

| Field | Type | Default | Description |
|---|---|---|---|
| `app_id` | `str \| None` | `None` | App identifier |
| `subject` | `str \| None` | `None` | Email subject line |
| `from_` | `str \| None` | `None` | From address (alias: `from`) |
| `reply_to` | `str \| None` | `None` | Reply-to address |
| `body` | `str \| None` | `None` | HTML body |
| `plaintext_body` | `str \| None` | `None` | Plain text body |
| `preheader` | `str \| None` | `None` | Email preheader text |
| `email_template_id` | `str \| None` | `None` | Email template ID |

### WebhookMessage

| Field | Type | Default | Description |
|---|---|---|---|
| `url` | `str` | (required) | Webhook URL |
| `method` | `str` | `"POST"` | HTTP method |
| `body` | `str \| None` | `None` | Request body |
| `headers` | `dict[str, str]` | `{}` | Request headers |
| `content_type` | `str` | `"application/json"` | Content type |

### ContentCard

| Field | Type | Default | Description |
|---|---|---|---|
| `title` | `str \| None` | `None` | Card title |
| `description` | `str \| None` | `None` | Card description |
| `image_url` | `str \| None` | `None` | Image URL |
| `url` | `str \| None` | `None` | Click-through URL |
| `extras` | `dict[str, Any]` | `{}` | Extra key-value pairs |

### Recipient

| Field | Type | Default | Description |
|---|---|---|---|
| `external_user_id` | `str \| None` | `None` | External user ID |
| `user_alias` | `UserAlias \| None` | `None` | User alias |
| `trigger_properties` | `dict[str, Any]` | `{}` | Per-recipient trigger properties |

### MessageSendRequest

| Field | Type | Default | Description |
|---|---|---|---|
| `external_user_ids` | `list[str]` | `[]` | Target user IDs |
| `user_aliases` | `list[UserAlias]` | `[]` | Target user aliases |
| `segment_id` | `str \| None` | `None` | Target segment ID |
| `messages` | `Messages` | `Messages()` | Message content |
| `broadcast` | `bool` | `False` | Send to entire segment |

### MessageSendResponse

| Field | Type | Description |
|---|---|---|
| `message` | `str` | Status message |
| `dispatch_id` | `str \| None` | Dispatch identifier |
| `errors` | `list[dict]` | Error details |
| `ok` | `bool` | `True` if `message == "success"` |

### CampaignTriggerSendRequest

| Field | Type | Default | Description |
|---|---|---|---|
| `campaign_id` | `str` | (required) | Campaign ID |
| `recipients` | `list[Recipient]` | `[]` | Target recipients |
| `broadcast` | `bool` | `False` | Send to all in segment |
| `trigger_properties` | `dict[str, Any]` | `{}` | Trigger properties |

### CanvasTriggerSendRequest

| Field | Type | Default | Description |
|---|---|---|---|
| `canvas_id` | `str` | (required) | Canvas ID |
| `recipients` | `list[Recipient]` | `[]` | Target recipients |
| `broadcast` | `bool` | `False` | Send to all in segment |
| `trigger_properties` | `dict[str, Any]` | `{}` | Trigger properties |
| `canvas_entry_properties` | `dict[str, Any]` | `{}` | Canvas entry properties |

---

## User Data Endpoints

### UserDataEndpoint / AsyncUserDataEndpoint

Accessed via `client.users`.

| Method | Parameters | Returns | Description |
|---|---|---|---|
| `track()` | `attributes`, `events`, `purchases` | `UserTrackResponse` | Track user data |
| `delete()` | `external_ids`, `braze_ids` | `BrazeResponse` | Delete users |
| `identify()` | `aliases_to_identify` | `BrazeResponse` | Identify alias users |
| `create_aliases()` | `user_aliases` | `BrazeResponse` | Create user aliases |

### MessagingEndpoint / AsyncMessagingEndpoint

Accessed via `client.messaging`.

| Method | Parameters | Returns | Description |
|---|---|---|---|
| `send()` | `messages`, `external_user_ids`, `segment_id`, `broadcast` | `MessageSendResponse` | Send a message |
| `trigger_campaign()` | `campaign_id`, `recipients`, `broadcast`, `trigger_properties` | `BrazeResponse` | Trigger a campaign |
| `trigger_canvas()` | `canvas_id`, `recipients`, `broadcast`, `trigger_properties`, `canvas_entry_properties` | `BrazeResponse` | Trigger a Canvas |

### ExportEndpoint / AsyncExportEndpoint

Accessed via `client.export`.

| Method | Parameters | Returns | Description |
|---|---|---|---|
| `export_users()` | `external_ids`, `user_aliases`, `fields_to_export` | `UserExportResponse` | Export user profiles |
| `list_campaigns()` | `page`, `include_archived`, `sort_direction`, `last_edit_time_gt` | `CampaignListResponse` | List campaigns |
| `list_canvases()` | `page`, `include_archived`, `sort_direction` | `CanvasListResponse` | List Canvases |

### TemplatesEndpoint / AsyncTemplatesEndpoint

Accessed via `client.templates`.

| Method | Parameters | Returns | Description |
|---|---|---|---|
| `list_email_templates()` | `modified_after`, `modified_before`, `limit`, `offset` | `EmailTemplateListResponse` | List email templates |
| `get_email_template()` | `email_template_id` | `EmailTemplateDetailResponse` | Get template details |

### EmailEndpoint / AsyncEmailEndpoint

Accessed via `client.email`.

| Method | Parameters | Returns | Description |
|---|---|---|---|
| `change_email_status()` | `email`, `subscription_state` | `BrazeResponse` | Change email subscription status |
| `remove_hard_bounce()` | `email` | `BrazeResponse` | Remove from hard-bounce list |
| `remove_spam()` | `email` | `BrazeResponse` | Remove from spam list |

### SubscriptionsEndpoint / AsyncSubscriptionsEndpoint

Accessed via `client.subscriptions`.

| Method | Parameters | Returns | Description |
|---|---|---|---|
| `set_status()` | `subscription_group_id`, `subscription_state`, `external_ids`, `emails`, `phones` | `BrazeResponse` | Set subscription status |
| `get_status()` | `subscription_group_id`, `external_ids`, `emails`, `phones` | `SubscriptionStatusResponse` | Get subscription status |

---

## Export Response Models

### UserExportResponse

| Field | Type | Description |
|---|---|---|
| `message` | `str` | Status message |
| `users` | `list[dict]` | User profile data |
| `ok` | `bool` | `True` if `message == "success"` |

### CampaignListResponse

| Field | Type | Description |
|---|---|---|
| `message` | `str` | Status message |
| `campaigns` | `list[CampaignInfo]` | Campaign objects |
| `ok` | `bool` | `True` if `message == "success"` |

### CampaignInfo

| Field | Type | Description |
|---|---|---|
| `id` | `str` | Campaign ID |
| `name` | `str` | Campaign name |
| `is_api_campaign` | `bool` | Whether it is an API campaign |
| `tags` | `list[str]` | Campaign tags |

### CanvasListResponse

| Field | Type | Description |
|---|---|---|
| `message` | `str` | Status message |
| `canvases` | `list[CanvasInfo]` | Canvas objects |
| `ok` | `bool` | `True` if `message == "success"` |

### CanvasInfo

| Field | Type | Description |
|---|---|---|
| `id` | `str` | Canvas ID |
| `name` | `str` | Canvas name |
| `tags` | `list[str]` | Canvas tags |

### EmailTemplateListResponse

| Field | Type | Description |
|---|---|---|
| `message` | `str` | Status message |
| `count` | `int` | Total template count |
| `templates` | `list[EmailTemplateInfo]` | Template objects |
| `ok` | `bool` | `True` if `message == "success"` |

### EmailTemplateInfo

| Field | Type | Description |
|---|---|---|
| `email_template_id` | `str` | Template ID |
| `template_name` | `str` | Template name |
| `created_at` | `str` | Creation timestamp |
| `updated_at` | `str` | Last update timestamp |
| `tags` | `list[str]` | Template tags |

### EmailTemplateDetailResponse

| Field | Type | Description |
|---|---|---|
| `message` | `str` | Status message |
| `email_template_id` | `str` | Template ID |
| `template_name` | `str` | Template name |
| `subject` | `str` | Email subject |
| `body` | `str` | HTML body |
| `plaintext_body` | `str \| None` | Plain text body |
| `preheader` | `str` | Preheader text |
| `created_at` | `str` | Creation timestamp |
| `updated_at` | `str` | Last update timestamp |
| `tags` | `list[str]` | Template tags |
| `ok` | `bool` | `True` if `message == "success"` |

### SubscriptionStatusResponse

| Field | Type | Description |
|---|---|---|
| `message` | `str` | Status message |
| `status` | `list[dict]` | Subscription status entries |
| `ok` | `bool` | `True` if `message == "success"` |

---

## Batch Processing

### BatchProcessor

Created via `client.batch()`.

| Method | Parameters | Returns | Description |
|---|---|---|---|
| `track_users()` | `attributes`, `events`, `purchases` | `BatchResult` | Auto-chunk and send user data |

### AsyncBatchProcessor

Created via `async_client.batch()`.

| Method | Parameters | Returns | Description |
|---|---|---|---|
| `track_users()` | `attributes`, `events`, `purchases` | `BatchResult` | Async auto-chunk and send |

### BatchResult

| Field | Type | Description |
|---|---|---|
| `total_processed` | `int` | Total items processed |
| `total_errors` | `int` | Total error count |
| `batch_count` | `int` | Number of batches sent |
| `errors` | `list[dict]` | All errors from all batches |
| `responses` | `list[UserTrackResponse]` | Individual batch responses |
| `ok` | `bool` | `True` if `total_errors == 0` |

---

## Rate Limiting

### RateLimiter

Thread-safe rate limiter that reads Braze response headers.

| Method | Parameters | Returns | Description |
|---|---|---|---|
| `update()` | `info: RateLimitInfo` | `None` | Update state from response headers |
| `wait_if_needed()` | | `float` | Block until safe to send; returns seconds waited |
| `async_wait_if_needed()` | | `float` | Async version of `wait_if_needed()` |

### RateLimitInfo

| Field | Type | Description |
|---|---|---|
| `limit` | `int \| None` | Total request limit per window |
| `remaining` | `int \| None` | Remaining requests in window |
| `reset_at` | `float \| None` | Unix timestamp of window reset |

| Method / Property | Returns | Description |
|---|---|---|
| `from_headers(headers)` | `RateLimitInfo` | Parse from HTTP response headers |
| `seconds_until_reset` | `float` | Seconds until rate limit resets |

---

## Retry Policy

### RetryPolicy

| Field | Type | Default | Description |
|---|---|---|---|
| `max_retries` | `int` | `3` | Maximum retry attempts |
| `backoff_factor` | `float` | `0.5` | Backoff multiplier |
| `retryable_status_codes` | `frozenset[int]` | `{429, 500, 502, 503, 504}` | Status codes to retry |

| Method | Parameters | Returns | Description |
|---|---|---|---|
| `execute()` | `client, request` | `httpx.Response` | Send with sync retries |
| `async_execute()` | `client, request` | `httpx.Response` | Send with async retries |

---

## Error Classes

### BrazeError

Base exception for all brazekit errors. Inherits from `Exception`.

### BrazeAPIError

HTTP error from the Braze API. Inherits from `BrazeError`.

| Attribute | Type | Description |
|---|---|---|
| `status_code` | `int` | HTTP status code |
| `response_body` | `dict` | Raw response body |
| `errors` | `list[str]` | Error messages from the API |

### BrazeRateLimitError

429 rate limit error. Inherits from `BrazeAPIError`.

| Attribute | Type | Description |
|---|---|---|
| `retry_after` | `float \| None` | Seconds to wait before retrying |

### BrazeValidationError

Local validation failure before sending a request. Inherits from `BrazeError`.

---

## Testing Utilities

### MockBrazeClient

Drop-in replacement for `BrazeClient` that records calls without HTTP.

| Attribute | Type | Description |
|---|---|---|
| `calls` | `list[RecordedCall]` | All recorded API calls |
| `users` | mock endpoint | User data mock |
| `messaging` | mock endpoint | Messaging mock |
| `export` | mock endpoint | Export mock |

| Method | Returns | Description |
|---|---|---|
| `reset()` | `None` | Clear all recorded calls |
| `close()` | `None` | No-op for compatibility |

### RecordedCall

| Field | Type | Description |
|---|---|---|
| `endpoint` | `str` | API endpoint path (e.g., `"/users/track"`) |
| `method` | `str` | HTTP method (e.g., `"POST"`) |
| `kwargs` | `dict` | Keyword arguments passed to the method |

### Factory Functions

All in `brazekit.testing`:

| Function | Returns | Description |
|---|---|---|
| `make_user_attributes(external_id, email, **kwargs)` | `UserAttributes` | Create test attributes with defaults |
| `make_event(external_id, name, time, properties, **kwargs)` | `Event` | Create test event with defaults |
| `make_purchase(external_id, product_id, price, currency, time, properties, **kwargs)` | `Purchase` | Create test purchase with defaults |
| `make_user_alias(alias_name, alias_label)` | `UserAlias` | Create test alias with defaults |
| `make_user_alias_entry(external_id, alias_name, alias_label)` | `UserAliasEntry` | Create test alias entry with defaults |
