# Exporting Data

The `client.export` endpoint group provides methods for exporting user data and listing campaigns and Canvases.

## Exporting Users

Export user profiles by external ID:

```python
from brazekit import BrazeClient, BrazeConfig, Instance

config = BrazeConfig(api_key="your-api-key", instance=Instance.US_01)

with BrazeClient(config) as client:
    response = client.export.export_users(
        external_ids=["user-123", "user-456"]
    )

    if response.ok:
        for user in response.users:
            print(f"{user.get('external_id')}: {user.get('email')}")
```

### Selecting specific fields

Limit the fields returned to reduce response size:

```python
response = client.export.export_users(
    external_ids=["user-123"],
    fields_to_export=["external_id", "email", "first_name", "custom_attributes"],
)

for user in response.users:
    print(user.get("first_name"))
    print(user.get("custom_attributes"))
```

### Exporting by user alias

```python
response = client.export.export_users(
    user_aliases=[
        {"alias_name": "anon-session-abc", "alias_label": "session"}
    ],
    fields_to_export=["external_id", "email"],
)
```

## Listing Campaigns

Retrieve a paginated list of campaigns:

```python
from brazekit import BrazeClient, BrazeConfig, Instance

config = BrazeConfig(api_key="your-api-key", instance=Instance.US_01)

with BrazeClient(config) as client:
    response = client.export.list_campaigns(page=0)

    if response.ok:
        for campaign in response.campaigns:
            print(f"{campaign.name} (id={campaign.id}, api={campaign.is_api_campaign})")
            print(f"  Tags: {campaign.tags}")
```

### Filtering and sorting

```python
# Include archived campaigns
response = client.export.list_campaigns(
    page=0,
    include_archived=True,
    sort_direction="desc",
)

# Filter by last edit time
response = client.export.list_campaigns(
    last_edit_time_gt="2026-01-01T00:00:00",
)
```

### Paginating through all campaigns

```python
all_campaigns = []
page = 0

while True:
    response = client.export.list_campaigns(page=page)
    if not response.campaigns:
        break
    all_campaigns.extend(response.campaigns)
    page += 1

print(f"Total campaigns: {len(all_campaigns)}")
```

## Listing Canvases

Retrieve a paginated list of Canvases:

```python
from brazekit import BrazeClient, BrazeConfig, Instance

config = BrazeConfig(api_key="your-api-key", instance=Instance.US_01)

with BrazeClient(config) as client:
    response = client.export.list_canvases(page=0)

    if response.ok:
        for canvas in response.canvases:
            print(f"{canvas.name} (id={canvas.id})")
            print(f"  Tags: {canvas.tags}")
```

### Filtering and sorting

```python
response = client.export.list_canvases(
    page=0,
    include_archived=True,
    sort_direction="asc",
)
```

### Paginating through all Canvases

```python
all_canvases = []
page = 0

while True:
    response = client.export.list_canvases(page=page)
    if not response.canvases:
        break
    all_canvases.extend(response.canvases)
    page += 1

print(f"Total Canvases: {len(all_canvases)}")
```

## Response Models

### UserExportResponse

Returned by `export_users()`:

| Field | Type | Description |
|---|---|---|
| `message` | `str` | Status message (`"success"` on success) |
| `users` | `list[dict]` | List of user profile dicts |
| `ok` | `bool` | `True` if `message == "success"` |

### CampaignListResponse

Returned by `list_campaigns()`:

| Field | Type | Description |
|---|---|---|
| `message` | `str` | Status message |
| `campaigns` | `list[CampaignInfo]` | List of campaign objects |
| `ok` | `bool` | `True` if `message == "success"` |

Each `CampaignInfo` has: `id`, `name`, `is_api_campaign`, `tags`.

### CanvasListResponse

Returned by `list_canvases()`:

| Field | Type | Description |
|---|---|---|
| `message` | `str` | Status message |
| `canvases` | `list[CanvasInfo]` | List of Canvas objects |
| `ok` | `bool` | `True` if `message == "success"` |

Each `CanvasInfo` has: `id`, `name`, `tags`.

## Async Usage

All export methods are available on the async client:

```python
import asyncio
from brazekit import AsyncBrazeClient, BrazeConfig, Instance

async def main():
    config = BrazeConfig(api_key="your-api-key", instance=Instance.US_01)
    async with AsyncBrazeClient(config) as client:
        response = await client.export.export_users(
            external_ids=["user-123"]
        )
        print(response.users)

asyncio.run(main())
```

See [Async Usage](async.md) for more details.
