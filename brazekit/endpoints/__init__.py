from __future__ import annotations

from brazekit.endpoints.email import AsyncEmailEndpoint, EmailEndpoint
from brazekit.endpoints.export import AsyncExportEndpoint, ExportEndpoint
from brazekit.endpoints.messaging import AsyncMessagingEndpoint, MessagingEndpoint
from brazekit.endpoints.subscriptions import AsyncSubscriptionsEndpoint, SubscriptionsEndpoint
from brazekit.endpoints.templates import AsyncTemplatesEndpoint, TemplatesEndpoint
from brazekit.endpoints.user_data import AsyncUserDataEndpoint, UserDataEndpoint

__all__ = [
    "AsyncEmailEndpoint",
    "AsyncExportEndpoint",
    "AsyncMessagingEndpoint",
    "AsyncSubscriptionsEndpoint",
    "AsyncTemplatesEndpoint",
    "AsyncUserDataEndpoint",
    "EmailEndpoint",
    "ExportEndpoint",
    "MessagingEndpoint",
    "SubscriptionsEndpoint",
    "TemplatesEndpoint",
    "UserDataEndpoint",
]
