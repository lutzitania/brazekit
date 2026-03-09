# brazekit

A modern, fully-typed Python SDK for the Braze REST API.

[![PyPI version](https://img.shields.io/pypi/v/brazekit.svg)](https://pypi.org/project/brazekit/)
[![Python versions](https://img.shields.io/pypi/pyversions/brazekit.svg)](https://pypi.org/project/brazekit/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![Tests](https://img.shields.io/github/actions/workflow/status/brazekit/brazekit/tests.yml?label=tests)](https://github.com/brazekit/brazekit/actions)

## Features

- **Pydantic v2 models** with full validation for all request and response types
- **Sync and async clients** powered by httpx
- **Automatic batching** for bulk `/users/track` operations
- **Rate limit handling** with automatic backoff and retry
- **Testing utilities** including `MockBrazeClient` and factory functions
- **Fully typed** with `py.typed` marker for mypy and IDE support
- **Python 3.10+** support

## Installation

```bash
pip install brazekit
```

## Quick Start

```python
from brazekit import BrazeClient, BrazeConfig, Instance, UserAttributes

config = BrazeConfig(api_key="your-api-key", instance=Instance.US_01)

with BrazeClient(config) as client:
    response = client.users.track(
        attributes=[
            UserAttributes(
                external_id="user-123",
                email="user@example.com",
                first_name="Jane",
                custom_attributes={"plan": "premium"},
            )
        ]
    )
    print(response.ok)  # True
```

## Documentation

- [Getting Started](docs/getting-started.md) -- Installation, configuration, and your first API call
- [User Data](docs/user-data.md) -- Tracking attributes, events, purchases, and user management
- [Messaging](docs/messaging.md) -- Sending messages, triggering campaigns and Canvases
- [Exporting Data](docs/export.md) -- User export, campaign and Canvas listings
- [Async Usage](docs/async.md) -- Using the async client for concurrent operations
- [Batch Operations & Rate Limits](docs/batch-and-rate-limits.md) -- Bulk operations and retry policies
- [Testing](docs/testing.md) -- MockBrazeClient, factories, and pytest patterns
- [API Reference](docs/api-reference.md) -- Complete class and method reference

## Contributing

Contributions are welcome. To get started:

```bash
git clone https://github.com/brazekit/brazekit.git
cd brazekit
pip install -e ".[dev]"
```

Run the test suite:

```bash
pytest
```

Run linting and type checks:

```bash
ruff check .
mypy brazekit
```

Please open an issue before submitting large changes.

## License

MIT License. See [LICENSE](LICENSE) for details.
