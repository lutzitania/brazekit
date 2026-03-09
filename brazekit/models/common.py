from __future__ import annotations

from pydantic import BaseModel, Field

__all__ = [
    "BrazeResponse",
    "ErrorDetail",
    "Identifier",
]


class ErrorDetail(BaseModel):
    """A single error returned inside a Braze API response."""

    type: str | None = None
    input_array: str | None = None
    index: int | None = None
    message: str = ""


class BrazeResponse(BaseModel):
    """Standard envelope for Braze API responses."""

    message: str = ""
    errors: list[ErrorDetail] = Field(default_factory=list)

    model_config = {"populate_by_name": True, "extra": "allow"}

    @property
    def ok(self) -> bool:
        """True when the API reported success."""
        return self.message == "success"


class Identifier(BaseModel):
    """Flexible user identifier accepted by many Braze endpoints."""

    external_id: str | None = None
    braze_id: str | None = None
    user_alias: UserAlias | None = None

    model_config = {"populate_by_name": True}


class UserAlias(BaseModel):
    """A Braze user alias."""

    alias_name: str
    alias_label: str


# Resolve forward ref
Identifier.model_rebuild()
