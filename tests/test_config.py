"""Tests for brazekit.config — BrazeConfig and Instance enum."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from brazekit.config import BrazeConfig, Instance


class TestInstance:
    """Tests for the Instance enum."""

    def test_us_instances_exist(self) -> None:
        assert Instance.US_01.value == "US-01"
        assert Instance.US_08.value == "US-08"

    def test_eu_instances_exist(self) -> None:
        assert Instance.EU_01.value == "EU-01"
        assert Instance.EU_02.value == "EU-02"

    def test_is_str_enum(self) -> None:
        assert isinstance(Instance.US_01, str)

    @pytest.mark.parametrize(
        "instance,expected_url",
        [
            (Instance.US_01, "https://rest.iad-01.braze.com"),
            (Instance.US_02, "https://rest.iad-02.braze.com"),
            (Instance.US_06, "https://rest.iad-06.braze.com"),
            (Instance.EU_01, "https://rest.fra-01.braze.eu"),
            (Instance.EU_02, "https://rest.fra-02.braze.eu"),
        ],
    )
    def test_base_url_property(self, instance: Instance, expected_url: str) -> None:
        assert instance.base_url == expected_url

    def test_all_instances_have_urls(self) -> None:
        for inst in Instance:
            assert inst.base_url.startswith("https://")


class TestBrazeConfig:
    """Tests for BrazeConfig."""

    def test_create_with_instance(self) -> None:
        config = BrazeConfig(api_key="key", instance=Instance.US_01)
        assert config.api_key == "key"
        assert config.instance == Instance.US_01
        assert config.base_url == "https://rest.iad-01.braze.com"

    def test_create_with_base_url(self) -> None:
        config = BrazeConfig(api_key="key", base_url="https://custom.braze.com")
        assert config.base_url == "https://custom.braze.com"
        assert config.instance is None

    def test_base_url_strips_trailing_slash(self) -> None:
        config = BrazeConfig(api_key="key", base_url="https://custom.braze.com/")
        assert config.base_url == "https://custom.braze.com"

    def test_requires_instance_or_base_url(self) -> None:
        with pytest.raises(ValidationError, match="Either 'instance' or 'base_url'"):
            BrazeConfig(api_key="key")

    def test_both_instance_and_base_url_uses_base_url(self) -> None:
        config = BrazeConfig(
            api_key="key",
            instance=Instance.US_01,
            base_url="https://override.com",
        )
        assert config.base_url == "https://override.com"

    def test_default_timeout(self) -> None:
        config = BrazeConfig(api_key="key", instance=Instance.US_01)
        assert config.timeout == 30.0

    def test_custom_timeout(self) -> None:
        config = BrazeConfig(api_key="key", instance=Instance.US_01, timeout=60.0)
        assert config.timeout == 60.0

    def test_default_max_retries(self) -> None:
        config = BrazeConfig(api_key="key", instance=Instance.US_01)
        assert config.max_retries == 3

    def test_default_backoff_factor(self) -> None:
        config = BrazeConfig(api_key="key", instance=Instance.US_01)
        assert config.backoff_factor == 0.5

    def test_get_base_url(self) -> None:
        config = BrazeConfig(api_key="key", instance=Instance.EU_01)
        assert config.get_base_url() == "https://rest.fra-01.braze.eu"
