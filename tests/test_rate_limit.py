"""Tests for brazekit.rate_limit — RateLimiter and RateLimitInfo."""

from __future__ import annotations

import time
from unittest.mock import patch

import httpx
import pytest

from brazekit.rate_limit import RateLimitInfo, RateLimiter


class TestRateLimitInfo:
    """Tests for RateLimitInfo."""

    def test_from_headers_all_present(self) -> None:
        headers = httpx.Headers(
            {
                "X-RateLimit-Limit": "250000",
                "X-RateLimit-Remaining": "249990",
                "X-RateLimit-Reset": "1700000000",
            }
        )
        info = RateLimitInfo.from_headers(headers)
        assert info.limit == 250000
        assert info.remaining == 249990
        assert info.reset_at == 1700000000.0

    def test_from_headers_missing_fields(self) -> None:
        headers = httpx.Headers({})
        info = RateLimitInfo.from_headers(headers)
        assert info.limit is None
        assert info.remaining is None
        assert info.reset_at is None

    def test_from_headers_partial(self) -> None:
        headers = httpx.Headers({"X-RateLimit-Remaining": "100"})
        info = RateLimitInfo.from_headers(headers)
        assert info.remaining == 100
        assert info.limit is None
        assert info.reset_at is None

    def test_from_headers_invalid_values(self) -> None:
        headers = httpx.Headers(
            {
                "X-RateLimit-Limit": "not-a-number",
                "X-RateLimit-Remaining": "abc",
                "X-RateLimit-Reset": "invalid",
            }
        )
        info = RateLimitInfo.from_headers(headers)
        assert info.limit is None
        assert info.remaining is None
        assert info.reset_at is None

    def test_seconds_until_reset_future(self) -> None:
        future = time.time() + 60.0
        info = RateLimitInfo(reset_at=future)
        secs = info.seconds_until_reset
        assert 58.0 < secs <= 60.0

    def test_seconds_until_reset_past(self) -> None:
        past = time.time() - 10.0
        info = RateLimitInfo(reset_at=past)
        assert info.seconds_until_reset == 0.0

    def test_seconds_until_reset_none(self) -> None:
        info = RateLimitInfo()
        assert info.seconds_until_reset == 0.0

    def test_init_direct(self) -> None:
        info = RateLimitInfo(limit=1000, remaining=500, reset_at=1700000000.0)
        assert info.limit == 1000
        assert info.remaining == 500
        assert info.reset_at == 1700000000.0


class TestRateLimiter:
    """Tests for RateLimiter."""

    def test_initial_state_no_wait(self) -> None:
        rl = RateLimiter()
        waited = rl.wait_if_needed()
        assert waited == 0.0

    def test_update_with_remaining(self) -> None:
        rl = RateLimiter()
        info = RateLimitInfo(remaining=100, reset_at=time.time() + 60)
        rl.update(info)
        waited = rl.wait_if_needed()
        assert waited == 0.0  # remaining > 0

    def test_update_with_zero_remaining_waits(self) -> None:
        """When remaining=0 and reset is in the future, should wait."""
        rl = RateLimiter()
        reset_time = time.time() + 0.1  # 100ms in the future
        info = RateLimitInfo(remaining=0, reset_at=reset_time)
        rl.update(info)

        start = time.time()
        waited = rl.wait_if_needed()
        elapsed = time.time() - start

        assert waited > 0.0
        assert elapsed >= 0.05  # Should have actually waited

    def test_update_with_zero_remaining_past_reset(self) -> None:
        """When remaining=0 but reset is in the past, should not wait."""
        rl = RateLimiter()
        info = RateLimitInfo(remaining=0, reset_at=time.time() - 10)
        rl.update(info)
        waited = rl.wait_if_needed()
        assert waited == 0.0

    def test_update_partial_info(self) -> None:
        """Only updates fields that are not None."""
        rl = RateLimiter()
        info1 = RateLimitInfo(remaining=10)
        rl.update(info1)
        # remaining is updated but reset_at is still None
        assert rl._remaining == 10
        assert rl._reset_at is None

    def test_update_overwrites_previous(self) -> None:
        rl = RateLimiter()
        info1 = RateLimitInfo(remaining=10, reset_at=1000.0)
        rl.update(info1)
        info2 = RateLimitInfo(remaining=5, reset_at=2000.0)
        rl.update(info2)
        assert rl._remaining == 5
        assert rl._reset_at == 2000.0

    def test_no_wait_when_remaining_none(self) -> None:
        """If remaining was never set, no wait needed."""
        rl = RateLimiter()
        info = RateLimitInfo(reset_at=time.time() + 100)
        rl.update(info)
        waited = rl.wait_if_needed()
        assert waited == 0.0

    @pytest.mark.asyncio
    async def test_async_wait_if_needed_no_wait(self) -> None:
        rl = RateLimiter()
        waited = await rl.async_wait_if_needed()
        assert waited == 0.0

    @pytest.mark.asyncio
    async def test_async_wait_if_needed_waits(self) -> None:
        rl = RateLimiter()
        info = RateLimitInfo(remaining=0, reset_at=time.time() + 0.1)
        rl.update(info)
        waited = await rl.async_wait_if_needed()
        assert waited > 0.0
