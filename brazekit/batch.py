from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from brazekit.models.user_data import (
    Event,
    Purchase,
    UserAttributes,
    UserTrackResponse,
)

__all__ = ["BatchProcessor", "AsyncBatchProcessor", "BatchResult"]


@dataclass
class BatchResult:
    """Aggregated result across all batches."""

    total_processed: int = 0
    total_errors: int = 0
    batch_count: int = 0
    errors: list[dict[str, Any]] = field(default_factory=list)
    responses: list[UserTrackResponse] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        """True if no errors occurred across all batches."""
        return self.total_errors == 0


class BatchProcessor:
    """Auto-chunking processor for bulk /users/track operations.

    Splits large payloads into Braze-compliant batches (default 75 items)
    and sends them sequentially, respecting rate limits.
    """

    def __init__(self, client: Any, max_batch_size: int = 75) -> None:
        self._client = client
        self._max_batch_size = max_batch_size

    def track_users(
        self,
        attributes: list[UserAttributes] | None = None,
        events: list[Event] | None = None,
        purchases: list[Purchase] | None = None,
    ) -> BatchResult:
        """Chunk and send user data across multiple /users/track calls."""
        attributes = attributes or []
        events = events or []
        purchases = purchases or []

        batches = _build_batches(attributes, events, purchases, self._max_batch_size)
        result = BatchResult()

        for batch_attrs, batch_events, batch_purchases in batches:
            resp = self._client.users.track(
                attributes=batch_attrs or None,
                events=batch_events or None,
                purchases=batch_purchases or None,
            )
            result.batch_count += 1
            result.responses.append(resp)
            result.total_processed += (
                (resp.attributes_processed or 0)
                + (resp.events_processed or 0)
                + (resp.purchases_processed or 0)
            )
            if resp.errors:
                result.total_errors += len(resp.errors)
                result.errors.extend(resp.errors)

        return result


class AsyncBatchProcessor:
    """Async version of BatchProcessor."""

    def __init__(self, client: Any, max_batch_size: int = 75) -> None:
        self._client = client
        self._max_batch_size = max_batch_size

    async def track_users(
        self,
        attributes: list[UserAttributes] | None = None,
        events: list[Event] | None = None,
        purchases: list[Purchase] | None = None,
    ) -> BatchResult:
        """Chunk and send user data across multiple async /users/track calls."""
        attributes = attributes or []
        events = events or []
        purchases = purchases or []

        batches = _build_batches(attributes, events, purchases, self._max_batch_size)
        result = BatchResult()

        for batch_attrs, batch_events, batch_purchases in batches:
            resp = await self._client.users.track(
                attributes=batch_attrs or None,
                events=batch_events or None,
                purchases=batch_purchases or None,
            )
            result.batch_count += 1
            result.responses.append(resp)
            result.total_processed += (
                (resp.attributes_processed or 0)
                + (resp.events_processed or 0)
                + (resp.purchases_processed or 0)
            )
            if resp.errors:
                result.total_errors += len(resp.errors)
                result.errors.extend(resp.errors)

        return result


def _build_batches(
    attributes: list[UserAttributes],
    events: list[Event],
    purchases: list[Purchase],
    max_size: int,
) -> list[tuple[list[UserAttributes], list[Event], list[Purchase]]]:
    """Split items into batches where total items per batch <= max_size."""
    batches: list[tuple[list[UserAttributes], list[Event], list[Purchase]]] = []

    attr_chunks = _chunk(attributes, max_size)
    event_chunks = _chunk(events, max_size)
    purchase_chunks = _chunk(purchases, max_size)

    # If all lists are empty, return nothing
    if not attr_chunks and not event_chunks and not purchase_chunks:
        return []

    # Zip chunks together, padding shorter lists with empty lists
    max_chunks = max(len(attr_chunks), len(event_chunks), len(purchase_chunks))
    for i in range(max_chunks):
        batch_a = attr_chunks[i] if i < len(attr_chunks) else []
        batch_e = event_chunks[i] if i < len(event_chunks) else []
        batch_p = purchase_chunks[i] if i < len(purchase_chunks) else []
        batches.append((batch_a, batch_e, batch_p))

    return batches


def _chunk(items: list, size: int) -> list[list]:  # type: ignore[type-arg]
    """Split a list into chunks of at most `size`."""
    if not items:
        return []
    return [items[i : i + size] for i in range(0, len(items), size)]
