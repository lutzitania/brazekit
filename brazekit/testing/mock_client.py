from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from brazekit.models.common import BrazeResponse
from brazekit.models.messaging import MessageSendResponse
from brazekit.models.user_data import UserTrackResponse

__all__ = ["MockBrazeClient", "RecordedCall"]


@dataclass
class RecordedCall:
    """A single recorded API call."""

    endpoint: str
    method: str
    kwargs: dict[str, Any] = field(default_factory=dict)


class _MockUserDataEndpoint:
    """Mock user data endpoint that records calls."""

    def __init__(self, recorder: list[RecordedCall]) -> None:
        self._recorder = recorder

    def track(self, **kwargs: Any) -> UserTrackResponse:
        """Record a /users/track call."""
        self._recorder.append(RecordedCall(endpoint="/users/track", method="POST", kwargs=kwargs))
        attrs = kwargs.get("attributes") or []
        events = kwargs.get("events") or []
        purchases = kwargs.get("purchases") or []
        return UserTrackResponse(
            message="success",
            attributes_processed=len(attrs),
            events_processed=len(events),
            purchases_processed=len(purchases),
        )

    def delete(self, **kwargs: Any) -> BrazeResponse:
        """Record a /users/delete call."""
        self._recorder.append(
            RecordedCall(endpoint="/users/delete", method="POST", kwargs=kwargs)
        )
        return BrazeResponse(message="success")

    def identify(self, **kwargs: Any) -> BrazeResponse:
        """Record a /users/identify call."""
        self._recorder.append(
            RecordedCall(endpoint="/users/identify", method="POST", kwargs=kwargs)
        )
        return BrazeResponse(message="success")

    def create_aliases(self, **kwargs: Any) -> BrazeResponse:
        """Record a /users/alias/new call."""
        self._recorder.append(
            RecordedCall(endpoint="/users/alias/new", method="POST", kwargs=kwargs)
        )
        return BrazeResponse(message="success")


class _MockMessagingEndpoint:
    """Mock messaging endpoint that records calls."""

    def __init__(self, recorder: list[RecordedCall]) -> None:
        self._recorder = recorder

    def send(self, **kwargs: Any) -> MessageSendResponse:
        """Record a /messages/send call."""
        self._recorder.append(
            RecordedCall(endpoint="/messages/send", method="POST", kwargs=kwargs)
        )
        return MessageSendResponse(message="success", dispatch_id="mock-dispatch-id")

    def trigger_campaign(self, **kwargs: Any) -> BrazeResponse:
        """Record a /campaigns/trigger/send call."""
        self._recorder.append(
            RecordedCall(endpoint="/campaigns/trigger/send", method="POST", kwargs=kwargs)
        )
        return BrazeResponse(message="success")

    def trigger_canvas(self, **kwargs: Any) -> BrazeResponse:
        """Record a /canvas/trigger/send call."""
        self._recorder.append(
            RecordedCall(endpoint="/canvas/trigger/send", method="POST", kwargs=kwargs)
        )
        return BrazeResponse(message="success")


class _MockExportEndpoint:
    """Mock export endpoint that records calls."""

    def __init__(self, recorder: list[RecordedCall]) -> None:
        self._recorder = recorder

    def export_users(self, **kwargs: Any) -> dict[str, Any]:
        """Record a /users/export/ids call."""
        self._recorder.append(
            RecordedCall(endpoint="/users/export/ids", method="POST", kwargs=kwargs)
        )
        return {"message": "success", "users": []}

    def list_campaigns(self, **kwargs: Any) -> dict[str, Any]:
        """Record a /campaigns/list call."""
        self._recorder.append(
            RecordedCall(endpoint="/campaigns/list", method="GET", kwargs=kwargs)
        )
        return {"message": "success", "campaigns": []}

    def list_canvases(self, **kwargs: Any) -> dict[str, Any]:
        """Record a /canvas/list call."""
        self._recorder.append(
            RecordedCall(endpoint="/canvas/list", method="GET", kwargs=kwargs)
        )
        return {"message": "success", "canvases": []}


class MockBrazeClient:
    """Drop-in replacement for BrazeClient that records all API calls.

    Usage in tests::

        from brazekit.testing import MockBrazeClient

        client = MockBrazeClient()
        client.users.track(attributes=[...])

        assert len(client.calls) == 1
        assert client.calls[0].endpoint == "/users/track"
    """

    def __init__(self) -> None:
        self.calls: list[RecordedCall] = []
        self.users = _MockUserDataEndpoint(self.calls)
        self.messaging = _MockMessagingEndpoint(self.calls)
        self.export = _MockExportEndpoint(self.calls)

    def reset(self) -> None:
        """Clear all recorded calls."""
        self.calls.clear()

    def close(self) -> None:
        """No-op for API compatibility."""

    def __enter__(self) -> MockBrazeClient:
        return self

    def __exit__(self, *args: object) -> None:
        pass
