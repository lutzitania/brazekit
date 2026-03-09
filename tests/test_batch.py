"""Tests for brazekit.batch — BatchProcessor chunking and aggregation."""

from __future__ import annotations

from datetime import datetime, timezone
from unittest.mock import MagicMock

import pytest

from brazekit.batch import BatchProcessor, BatchResult, _build_batches, _chunk
from brazekit.models.user_data import Event, Purchase, UserAttributes, UserTrackResponse
from brazekit.testing import MockBrazeClient


class TestChunk:
    """Tests for the _chunk helper function."""

    def test_empty_list(self) -> None:
        assert _chunk([], 10) == []

    def test_list_smaller_than_chunk_size(self) -> None:
        result = _chunk([1, 2, 3], 10)
        assert result == [[1, 2, 3]]

    def test_list_equals_chunk_size(self) -> None:
        result = _chunk([1, 2, 3], 3)
        assert result == [[1, 2, 3]]

    def test_list_larger_than_chunk_size(self) -> None:
        result = _chunk([1, 2, 3, 4, 5], 2)
        assert result == [[1, 2], [3, 4], [5]]

    def test_chunk_size_1(self) -> None:
        result = _chunk([1, 2, 3], 1)
        assert result == [[1], [2], [3]]

    def test_preserves_order(self) -> None:
        items = list(range(10))
        chunks = _chunk(items, 3)
        flat = [item for chunk in chunks for item in chunk]
        assert flat == items


class TestBuildBatches:
    """Tests for the _build_batches helper function."""

    def test_all_empty(self) -> None:
        result = _build_batches([], [], [], 75)
        assert result == []

    def test_only_attributes(self) -> None:
        attrs = [UserAttributes(external_id=f"u{i}") for i in range(5)]
        batches = _build_batches(attrs, [], [], 3)
        assert len(batches) == 2
        assert len(batches[0][0]) == 3  # first batch: 3 attributes
        assert len(batches[1][0]) == 2  # second batch: 2 attributes
        assert batches[0][1] == []  # no events
        assert batches[0][2] == []  # no purchases

    def test_only_events(self) -> None:
        now = datetime.now(timezone.utc)
        events = [Event(external_id=f"u{i}", name="e", time=now) for i in range(4)]
        batches = _build_batches([], events, [], 2)
        assert len(batches) == 2
        assert batches[0][0] == []  # no attributes
        assert len(batches[0][1]) == 2

    def test_mixed_types_zipped(self) -> None:
        now = datetime.now(timezone.utc)
        attrs = [UserAttributes(external_id=f"u{i}") for i in range(4)]
        events = [Event(external_id=f"u{i}", name="e", time=now) for i in range(2)]
        batches = _build_batches(attrs, events, [], 2)
        # attrs: 2 chunks, events: 1 chunk
        assert len(batches) == 2
        # First batch has attrs and events
        assert len(batches[0][0]) == 2
        assert len(batches[0][1]) == 2
        # Second batch has attrs but empty events
        assert len(batches[1][0]) == 2
        assert batches[1][1] == []

    def test_all_types_present(self) -> None:
        now = datetime.now(timezone.utc)
        attrs = [UserAttributes(external_id="u1")]
        events = [Event(external_id="u1", name="e", time=now)]
        purchases = [Purchase(external_id="u1", product_id="p", price=1.0, time=now)]
        batches = _build_batches(attrs, events, purchases, 75)
        assert len(batches) == 1
        assert len(batches[0][0]) == 1
        assert len(batches[0][1]) == 1
        assert len(batches[0][2]) == 1


class TestBatchResult:
    """Tests for BatchResult dataclass."""

    def test_defaults(self) -> None:
        result = BatchResult()
        assert result.total_processed == 0
        assert result.total_errors == 0
        assert result.batch_count == 0
        assert result.errors == []
        assert result.responses == []

    def test_ok_when_no_errors(self) -> None:
        result = BatchResult(total_errors=0)
        assert result.ok is True

    def test_not_ok_when_errors(self) -> None:
        result = BatchResult(total_errors=1)
        assert result.ok is False


class TestBatchProcessor:
    """Tests for BatchProcessor."""

    def test_default_batch_size(self) -> None:
        client = MockBrazeClient()
        bp = BatchProcessor(client)
        assert bp._max_batch_size == 75

    def test_custom_batch_size(self) -> None:
        client = MockBrazeClient()
        bp = BatchProcessor(client, max_batch_size=50)
        assert bp._max_batch_size == 50

    def test_track_users_single_batch(self) -> None:
        """Small data should result in a single batch."""
        client = MockBrazeClient()
        bp = BatchProcessor(client, max_batch_size=75)
        attrs = [UserAttributes(external_id=f"u{i}") for i in range(5)]

        result = bp.track_users(attributes=attrs)

        assert result.batch_count == 1
        assert result.total_processed == 5  # 5 attributes processed
        assert result.ok is True
        assert len(client.calls) == 1

    def test_track_users_multiple_batches(self) -> None:
        """Data exceeding batch size should be split."""
        client = MockBrazeClient()
        bp = BatchProcessor(client, max_batch_size=3)
        attrs = [UserAttributes(external_id=f"u{i}") for i in range(7)]

        result = bp.track_users(attributes=attrs)

        assert result.batch_count == 3  # 3 + 3 + 1
        assert result.total_processed == 7
        assert len(client.calls) == 3

    def test_track_users_with_events(self) -> None:
        now = datetime.now(timezone.utc)
        client = MockBrazeClient()
        bp = BatchProcessor(client, max_batch_size=75)
        events = [Event(external_id=f"u{i}", name="e", time=now) for i in range(3)]

        result = bp.track_users(events=events)

        assert result.batch_count == 1
        assert result.total_processed == 3

    def test_track_users_with_purchases(self) -> None:
        now = datetime.now(timezone.utc)
        client = MockBrazeClient()
        bp = BatchProcessor(client, max_batch_size=75)
        purchases = [
            Purchase(external_id=f"u{i}", product_id="p", price=1.0, time=now)
            for i in range(2)
        ]

        result = bp.track_users(purchases=purchases)

        assert result.batch_count == 1
        assert result.total_processed == 2

    def test_track_users_empty(self) -> None:
        """No data should result in no batches."""
        client = MockBrazeClient()
        bp = BatchProcessor(client, max_batch_size=75)

        result = bp.track_users()

        assert result.batch_count == 0
        assert result.total_processed == 0
        assert result.ok is True
        assert len(client.calls) == 0

    def test_track_users_aggregates_errors(self) -> None:
        """Errors from multiple batches should be aggregated."""
        mock_client = MagicMock()
        mock_users = MagicMock()
        mock_client.users = mock_users

        # First call succeeds, second has errors
        mock_users.track.side_effect = [
            UserTrackResponse(
                message="success",
                attributes_processed=3,
                events_processed=0,
                purchases_processed=0,
            ),
            UserTrackResponse(
                message="success",
                attributes_processed=2,
                events_processed=0,
                purchases_processed=0,
                errors=[{"type": "invalid", "message": "bad field"}],
            ),
        ]

        bp = BatchProcessor(mock_client, max_batch_size=3)
        attrs = [UserAttributes(external_id=f"u{i}") for i in range(5)]
        result = bp.track_users(attributes=attrs)

        assert result.batch_count == 2
        assert result.total_processed == 5
        assert result.total_errors == 1
        assert len(result.errors) == 1
        assert result.ok is False

    def test_track_users_all_types_mixed(self) -> None:
        """Mix of attributes, events, and purchases."""
        now = datetime.now(timezone.utc)
        client = MockBrazeClient()
        bp = BatchProcessor(client, max_batch_size=75)

        attrs = [UserAttributes(external_id="u1")]
        events = [Event(external_id="u1", name="e", time=now)]
        purchases = [Purchase(external_id="u1", product_id="p", price=1.0, time=now)]

        result = bp.track_users(
            attributes=attrs,
            events=events,
            purchases=purchases,
        )

        assert result.batch_count == 1
        assert result.total_processed == 3  # 1 attr + 1 event + 1 purchase
