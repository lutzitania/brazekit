"""brazekit — A modern, typed Python SDK for the Braze REST API."""

from __future__ import annotations

from brazekit.async_client import AsyncBrazeClient
from brazekit.batch import AsyncBatchProcessor, BatchProcessor, BatchResult
from brazekit.client import BrazeClient
from brazekit.config import BrazeConfig, Instance
from brazekit.errors import (
    BrazeAPIError,
    BrazeError,
    BrazeRateLimitError,
    BrazeValidationError,
)
from brazekit.models.common import BrazeResponse, ErrorDetail, Identifier, UserAlias
from brazekit.models.messaging import (
    AndroidPush,
    ApplePush,
    CampaignTriggerSendRequest,
    CanvasTriggerSendRequest,
    ContentCard,
    EmailMessage,
    MessageSendRequest,
    MessageSendResponse,
    Messages,
    Recipient,
    WebhookMessage,
)
from brazekit.models.user_data import (
    Event,
    Purchase,
    UserAliasEntry,
    UserAliasRequest,
    UserAttributes,
    UserDeleteRequest,
    UserIdentifyRequest,
    UserTrackRequest,
    UserTrackResponse,
)
from brazekit.rate_limit import RateLimitInfo, RateLimiter
from brazekit.retry import RetryPolicy

__all__ = [
    # Clients
    "AsyncBrazeClient",
    "BrazeClient",
    # Config
    "BrazeConfig",
    "Instance",
    # Batch
    "AsyncBatchProcessor",
    "BatchProcessor",
    "BatchResult",
    # Errors
    "BrazeAPIError",
    "BrazeError",
    "BrazeRateLimitError",
    "BrazeValidationError",
    # Models — common
    "BrazeResponse",
    "ErrorDetail",
    "Identifier",
    "UserAlias",
    # Models — messaging
    "AndroidPush",
    "ApplePush",
    "CampaignTriggerSendRequest",
    "CanvasTriggerSendRequest",
    "ContentCard",
    "EmailMessage",
    "MessageSendRequest",
    "MessageSendResponse",
    "Messages",
    "Recipient",
    "WebhookMessage",
    # Models — user data
    "Event",
    "Purchase",
    "UserAliasEntry",
    "UserAliasRequest",
    "UserAttributes",
    "UserDeleteRequest",
    "UserIdentifyRequest",
    "UserTrackRequest",
    "UserTrackResponse",
    # Infrastructure
    "RateLimitInfo",
    "RateLimiter",
    "RetryPolicy",
]

__version__ = "0.1.0"
