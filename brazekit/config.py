from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, model_validator

__all__ = ["BrazeConfig", "Instance"]


class Instance(str, Enum):
    """Braze cluster / regional instance identifiers."""

    US_01 = "US-01"
    US_02 = "US-02"
    US_03 = "US-03"
    US_04 = "US-04"
    US_05 = "US-05"
    US_06 = "US-06"
    US_07 = "US-07"
    US_08 = "US-08"
    EU_01 = "EU-01"
    EU_02 = "EU-02"

    @property
    def base_url(self) -> str:
        """Return the REST API base URL for this instance."""
        return _INSTANCE_URLS[self]


_INSTANCE_URLS: dict[Instance, str] = {
    Instance.US_01: "https://rest.iad-01.braze.com",
    Instance.US_02: "https://rest.iad-02.braze.com",
    Instance.US_03: "https://rest.iad-03.braze.com",
    Instance.US_04: "https://rest.iad-04.braze.com",
    Instance.US_05: "https://rest.iad-05.braze.com",
    Instance.US_06: "https://rest.iad-06.braze.com",
    Instance.US_07: "https://rest.iad-07.braze.com",
    Instance.US_08: "https://rest.iad-08.braze.com",
    Instance.EU_01: "https://rest.fra-01.braze.eu",
    Instance.EU_02: "https://rest.fra-02.braze.eu",
}


class BrazeConfig(BaseModel):
    """Configuration for connecting to the Braze REST API."""

    api_key: str
    instance: Instance | None = None
    base_url: str | None = None
    timeout: float = 30.0
    max_retries: int = 3
    backoff_factor: float = 0.5

    model_config = {"populate_by_name": True}

    @model_validator(mode="after")
    def _resolve_base_url(self) -> BrazeConfig:
        if self.base_url is None and self.instance is None:
            raise ValueError("Either 'instance' or 'base_url' must be provided.")
        if self.base_url is None and self.instance is not None:
            self.base_url = self.instance.base_url
        # Strip trailing slash for consistency
        if self.base_url is not None:
            self.base_url = self.base_url.rstrip("/")
        return self

    def get_base_url(self) -> str:
        """Return the resolved base URL (never None after validation)."""
        assert self.base_url is not None  # guaranteed by validator
        return self.base_url
