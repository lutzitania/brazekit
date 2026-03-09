# Async Usage

brazekit provides `AsyncBrazeClient`, a fully async client built on `httpx.AsyncClient`. It mirrors the sync `BrazeClient` API exactly, with every method being an `async` coroutine.

## Setting Up the Async Client

```python
import asyncio
from brazekit import AsyncBrazeClient, BrazeConfig, Instance

async def main():
    config = BrazeConfig(api_key="your-api-key", instance=Instance.US_01)

    async with AsyncBrazeClient(config) as client:
        response = await client.users.track(
            attributes=[...]
        )
        print(response.ok)

asyncio.run(main())
```

## Async Context Manager

Always use `async with` to ensure the HTTP connection is properly closed:

```python
async with AsyncBrazeClient(config) as client:
    # use client here
    pass
# connection is closed automatically
```

If you prefer manual lifecycle management:

```python
client = AsyncBrazeClient(config)
try:
    response = await client.users.track(attributes=[...])
finally:
    await client.close()
```

## Full Example

```python
import asyncio
from datetime import datetime, timezone
from brazekit import (
    AsyncBrazeClient,
    BrazeConfig,
    Instance,
    UserAttributes,
    Event,
    Purchase,
)

async def main():
    config = BrazeConfig(api_key="your-api-key", instance=Instance.US_01)

    async with AsyncBrazeClient(config) as client:
        # Track user data
        response = await client.users.track(
            attributes=[
                UserAttributes(
                    external_id="user-123",
                    email="jane@example.com",
                    first_name="Jane",
                    custom_attributes={"plan": "premium"},
                )
            ],
            events=[
                Event(
                    external_id="user-123",
                    name="plan_upgraded",
                    time=datetime.now(timezone.utc),
                    properties={"from_plan": "free", "to_plan": "premium"},
                )
            ],
        )
        print(f"Tracked: attrs={response.attributes_processed}, events={response.events_processed}")

        # Export user data
        export = await client.export.export_users(
            external_ids=["user-123"],
            fields_to_export=["email", "first_name", "custom_attributes"],
        )
        for user in export.users:
            print(user)

        # List campaigns
        campaigns = await client.export.list_campaigns(page=0)
        for c in campaigns.campaigns:
            print(f"Campaign: {c.name}")

asyncio.run(main())
```

## Concurrent Operations

One of the key benefits of the async client is running multiple API calls concurrently with `asyncio.gather`:

```python
import asyncio
from brazekit import AsyncBrazeClient, BrazeConfig, Instance, UserAttributes

async def main():
    config = BrazeConfig(api_key="your-api-key", instance=Instance.US_01)

    async with AsyncBrazeClient(config) as client:
        # Prepare multiple track calls
        tasks = [
            client.users.track(
                attributes=[
                    UserAttributes(
                        external_id=f"user-{i}",
                        custom_attributes={"batch_id": "run-001"},
                    )
                ]
            )
            for i in range(10)
        ]

        # Execute all 10 calls concurrently
        responses = await asyncio.gather(*tasks)

        for resp in responses:
            print(f"OK: {resp.ok}, processed: {resp.attributes_processed}")

asyncio.run(main())
```

### Concurrent exports

```python
async def export_multiple_users(client, user_ids: list[str]):
    # Split into groups of 50 (Braze's per-request limit)
    chunks = [user_ids[i:i+50] for i in range(0, len(user_ids), 50)]

    tasks = [
        client.export.export_users(external_ids=chunk)
        for chunk in chunks
    ]

    responses = await asyncio.gather(*tasks)

    all_users = []
    for resp in responses:
        all_users.extend(resp.users)
    return all_users
```

## Async Batch Processing

The async client also supports automatic batching through `AsyncBatchProcessor`:

```python
import asyncio
from brazekit import AsyncBrazeClient, BrazeConfig, Instance, UserAttributes

async def main():
    config = BrazeConfig(api_key="your-api-key", instance=Instance.US_01)

    async with AsyncBrazeClient(config) as client:
        attributes = [
            UserAttributes(
                external_id=f"user-{i}",
                custom_attributes={"score": i},
            )
            for i in range(500)
        ]

        batch = client.batch(max_batch_size=75)
        result = await batch.track_users(attributes=attributes)

        print(f"Processed: {result.total_processed}")
        print(f"Batches: {result.batch_count}")
        print(f"OK: {result.ok}")

asyncio.run(main())
```

## Async Messaging

```python
import asyncio
from brazekit import (
    AsyncBrazeClient, BrazeConfig, Instance,
    Messages, EmailMessage, Recipient,
)

async def main():
    config = BrazeConfig(api_key="your-api-key", instance=Instance.US_01)

    async with AsyncBrazeClient(config) as client:
        # Direct send
        response = await client.messaging.send(
            messages=Messages(
                email=EmailMessage(
                    app_id="your-app-id",
                    subject="Async Hello",
                    from_="hello@example.com",
                    body="<p>Sent from an async client!</p>",
                )
            ),
            external_user_ids=["user-123"],
        )
        print(f"Dispatch ID: {response.dispatch_id}")

        # Trigger a campaign
        response = await client.messaging.trigger_campaign(
            campaign_id="campaign-abc",
            recipients=[
                Recipient(
                    external_user_id="user-123",
                    trigger_properties={"coupon": "ASYNC20"},
                )
            ],
        )
        print(f"Campaign triggered: {response.ok}")

asyncio.run(main())
```

## When to Use Async vs Sync

**Use the async client when:**
- Your application is already async (FastAPI, Starlette, aiohttp)
- You need to make many concurrent API calls
- You want to avoid blocking an event loop

**Use the sync client when:**
- You are writing scripts, CLI tools, or batch jobs
- Your application uses a synchronous framework (Flask, Django without async views)
- Simplicity matters more than concurrency

Both clients share the same configuration, models, and error types. You can switch between them by changing `BrazeClient` to `AsyncBrazeClient` and adding `async`/`await`.

## Available Async Endpoints

The async client has the same endpoint groups as the sync client:

| Property | Description |
|---|---|
| `client.users` | User data: track, delete, identify, create_aliases |
| `client.messaging` | Messaging: send, trigger_campaign, trigger_canvas |
| `client.export` | Export: export_users, list_campaigns, list_canvases |
| `client.templates` | Templates: list_email_templates, get_email_template |
| `client.email` | Email: change_email_status, remove_hard_bounce, remove_spam |
| `client.subscriptions` | Subscriptions: set_status, get_status |
