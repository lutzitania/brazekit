# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-03-09

### Added

- `BrazeClient` for synchronous API access and `AsyncBrazeClient` for async workflows.
- `BrazeConfig` with `Instance` enum for all Braze cluster URLs (US-01 through US-08, EU-01, EU-02).
- User data endpoints: track attributes/events/purchases, delete users, identify users, create aliases.
- Messaging endpoints: direct message send, campaign trigger, Canvas trigger.
- Export endpoints: user export by IDs, campaign list, Canvas list.
- Email management endpoints: change subscription status, remove hard bounces, remove spam entries.
- Subscription group endpoints: set and get subscription status.
- Email template endpoints: list templates, get template details.
- Pydantic v2 models with validation for all request and response types.
- Automatic rate limit handling with `RateLimiter` that reads `X-RateLimit-*` response headers.
- `RetryPolicy` with configurable exponential backoff for transient failures (429, 5xx).
- `BatchProcessor` and `AsyncBatchProcessor` for auto-chunking bulk `/users/track` calls.
- `MockBrazeClient` for unit testing without HTTP calls.
- Factory functions (`make_user_attributes`, `make_event`, `make_purchase`, `make_user_alias`, `make_user_alias_entry`) for generating test data.
- Full type annotations with `py.typed` marker.
