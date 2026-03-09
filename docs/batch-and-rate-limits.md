# Batch Operations & Rate Limits

brazekit handles bulk operations and rate limits automatically so you can focus on your data rather than API constraints.

## Automatic Batching

The Braze `/users/track` endpoint accepts a maximum of 75 items per request. When you have more data than that, the `BatchProcessor` automatically splits your payload into compliant chunks and sends them sequentially.

### Basic usage

```python
from brazekit import BrazeClient, BrazeConfig, Instance, UserAttributes

config = BrazeConfig(api_key="your-api-key", instance=Instance.US_01)

with BrazeClient(config) as client:
    # Create 200 user attributes
    attributes = [
        UserAttributes(
            external_id=f"user-{i}",
            email=f"user{i}@example.com",
            custom_attributes={"batch_run": "2026-03-09"},
        )
        for i in range(200)
    ]

    batch = client.batch()
    result = batch.track_users(attributes=attributes)

    print(f"Total processed: {result.total_processed}")  # 200
    print(f"Batches sent: {result.batch_count}")  # 3 (75 + 75 + 50)
    print(f"All OK: {result.ok}")  # True
```

### Configuring batch size

The default batch size is 75 (Braze's limit). You can lower it if needed:

```python
batch = client.batch(max_batch_size=50)
result = batch.track_users(attributes=attributes)
print(result.batch_count)  # 4 batches for 200 items
```

### Batching mixed data types

You can batch attributes, events, and purchases together. Each type is chunked independently:

```python
from datetime import datetime, timezone
from brazekit import (
    BrazeClient, BrazeConfig, Instance,
    UserAttributes, Event, Purchase,
)

config = BrazeConfig(api_key="your-api-key", instance=Instance.US_01)

with BrazeClient(config) as client:
    attributes = [
        UserAttributes(external_id=f"user-{i}", email=f"u{i}@example.com")
        for i in range(150)
    ]
    events = [
        Event(
            external_id=f"user-{i}",
            name="daily_login",
            time=datetime.now(timezone.utc),
        )
        for i in range(100)
    ]

    batch = client.batch()
    result = batch.track_users(attributes=attributes, events=events)

    print(f"Total processed: {result.total_processed}")
    print(f"Batches: {result.batch_count}")
```

## BatchResult

The `BatchResult` dataclass aggregates results across all batches:

| Field | Type | Description |
|---|---|---|
| `total_processed` | `int` | Total items processed across all batches |
| `total_errors` | `int` | Total error count across all batches |
| `batch_count` | `int` | Number of batch requests sent |
| `errors` | `list[dict]` | All errors collected from batch responses |
| `responses` | `list[UserTrackResponse]` | Individual response for each batch |
| `ok` | `bool` | `True` if `total_errors == 0` |

### Handling batch errors

```python
result = batch.track_users(attributes=attributes)

if not result.ok:
    print(f"{result.total_errors} errors across {result.batch_count} batches")
    for error in result.errors:
        print(f"  Error: {error}")

    # Inspect individual batch responses
    for i, resp in enumerate(result.responses):
        if resp.errors:
            print(f"Batch {i}: {resp.errors}")
```

## Rate Limit Handling

brazekit automatically tracks rate limit headers from Braze API responses and pauses requests when limits are reached.

### How it works

1. After every API response, the `RateLimiter` reads the `X-RateLimit-Limit`, `X-RateLimit-Remaining`, and `X-RateLimit-Reset` headers.
2. Before every request, it checks if the remaining quota is zero.
3. If the quota is exhausted, it sleeps until the reset time before sending the next request.

This happens transparently -- you do not need to configure anything.

### Rate limit information

You can inspect rate limit state via `RateLimitInfo`:

```python
import httpx
from brazekit import RateLimitInfo

# Parsing from response headers (done automatically by the client)
headers = httpx.Headers({
    "X-RateLimit-Limit": "250000",
    "X-RateLimit-Remaining": "249950",
    "X-RateLimit-Reset": "1741564800",
})
info = RateLimitInfo.from_headers(headers)
print(f"Limit: {info.limit}")
print(f"Remaining: {info.remaining}")
print(f"Seconds until reset: {info.seconds_until_reset}")
```

## Retry Policy

The `RetryPolicy` provides automatic retries with exponential backoff for transient failures.

### Default behavior

By default, `BrazeConfig` creates a retry policy with:
- `max_retries=3` -- up to 3 retry attempts (4 total requests)
- `backoff_factor=0.5` -- base delay multiplied by powers of 2

The delay formula is: `backoff_factor * (2 ^ attempt)`, producing delays of 0.5s, 1s, 2s for the three retries.

### Retryable status codes

These HTTP status codes are retried automatically:
- `429` -- Rate limit exceeded
- `500` -- Internal server error
- `502` -- Bad gateway
- `503` -- Service unavailable
- `504` -- Gateway timeout

Network transport errors (connection failures, timeouts) are also retried.

### Configuring retries

Set retry parameters through `BrazeConfig`:

```python
from brazekit import BrazeConfig, Instance

# More aggressive retries
config = BrazeConfig(
    api_key="your-api-key",
    instance=Instance.US_01,
    max_retries=5,
    backoff_factor=1.0,  # delays: 1s, 2s, 4s, 8s, 16s
)

# No retries
config = BrazeConfig(
    api_key="your-api-key",
    instance=Instance.US_01,
    max_retries=0,
)
```

### Retry-After header

For 429 responses, the retry policy respects the `Retry-After` header from Braze if present, using that delay instead of the exponential backoff calculation.

### What happens when retries are exhausted

If all retry attempts fail, brazekit raises the appropriate exception:
- `BrazeRateLimitError` for 429 responses
- `BrazeAPIError` for other HTTP errors
- The original `httpx.TransportError` for network failures

## Async Batch Processing

The `AsyncBatchProcessor` works identically to the sync version:

```python
import asyncio
from brazekit import AsyncBrazeClient, BrazeConfig, Instance, UserAttributes

async def main():
    config = BrazeConfig(api_key="your-api-key", instance=Instance.US_01)

    async with AsyncBrazeClient(config) as client:
        attributes = [
            UserAttributes(
                external_id=f"user-{i}",
                custom_attributes={"migrated": True},
            )
            for i in range(1000)
        ]

        batch = client.batch(max_batch_size=75)
        result = await batch.track_users(attributes=attributes)

        print(f"Processed {result.total_processed} users in {result.batch_count} batches")

asyncio.run(main())
```

The async rate limiter uses `asyncio.sleep` instead of `time.sleep`, so it does not block the event loop.

## Best Practices

1. **Use batching for bulk operations.** Always use `client.batch().track_users()` instead of calling `client.users.track()` in a loop when processing more than 75 items.

2. **Keep default retry settings for most use cases.** The defaults (3 retries, 0.5s backoff factor) work well for typical workloads.

3. **Increase retries for critical data.** If you cannot afford to lose data, increase `max_retries` and check `BatchResult.errors` to handle any remaining failures.

4. **Use async for high-throughput scenarios.** The async client with `asyncio.gather` can process multiple batch sequences concurrently across different data types.

5. **Monitor batch results.** Always check `result.ok` and inspect `result.errors` to detect partial failures in bulk operations.
